"""International organizations (docs/systems/mod_systems/organizations.md): off unless switched on, the window's figures are
the modifiers', every code a script writes has its words, every button's number means the same on both sides, and what
the system puts on a country comes off again."""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def read(rel):
    return (ROOT / rel).read_text(encoding="utf-8-sig")


def code(rel):
    return re.sub(r"#[^\n]*", "", read(rel))


def codes(folder, *names):
    return "\n".join(code(f"common/{folder}/te_io_{name}.txt") for name in names)


VALUES = codes("script_values", "values", "rules_values", "loyalty_values")
EFFECTS = codes("scripted_effects", "effects", "chair_effects", "dues_effects", "sets_effects", "loyalty_effects")
TRIGGERS = codes("scripted_triggers", "triggers", "rules_triggers", "loyalty_triggers")
SGUIS = codes("scripted_guis", "sguis", "sets_sguis", "agency_sguis", "joint_sguis", "relief_sguis")
CUSTOM = code("common/customizable_localization/te_io_custom_loc.txt")
MODIFIERS = code("common/static_modifiers/te_io_modifiers.txt")
ON_ACTIONS = code("common/on_actions/te_io_on_actions.txt")
MESSAGES = code("common/messages/te_io_messages.txt")
EVENTS = code("events/te_io_events.txt")
GUI = read("gui/te_organizations.gui")
PLAYS = re.findall(r"^(?:\w+:)?(dp_\w+) = \{(.*?)^\}", read("common/diplomatic_plays/te_unification_plays.txt"), re.M | re.S)
VANILLA_PLAYS = json.loads(read("vanilla_parsed/common/diplomatic_plays.json"))


def loc():
    out = {}
    for path in (ROOT / "localization/english").glob("te_*_l_english.yml"):
        for m in re.finditer(r'^ ([\w.]+):\d* "(.*)"\s*(?:# REVIEWED.*)?$', path.read_text(encoding="utf-8-sig"), re.M):
            out[m.group(1)] = m.group(2)
    return out


LOC = loc()


def vanilla_plays(node):
    """Each vanilla play and its war goal, wherever the snapshot nests them."""
    if isinstance(node, dict):
        for key, value in node.items():
            if key.startswith("dp_") and isinstance(value, list) and len(value) == 2 and isinstance(value[1], dict):
                yield key, value[1].get("war_goal", [None, None])[1]
            else:
                yield from vanilla_plays(value)
    elif isinstance(node, list):
        for value in node:
            yield from vanilla_plays(value)


def block(text, name):
    """The body of the top-level or nested entry `name = {`."""
    m = (re.search(rf"^{re.escape(name)} = \{{", text, re.M)
         or re.search(rf"^[ \t]*{re.escape(name)} = \{{", text, re.M))
    assert m, name
    depth, i = 1, m.end()
    while depth:
        depth += {"{": 1, "}": -1}.get(text[i], 0)
        i += 1
    return text[m.end():i - 1]


def number(text, name):
    return float(re.search(rf"^{name} = ([\d.]+)$", text, re.M).group(1))


EMBLEM_VALUES = (ROOT / "common/script_values/te_io_emblem_values.txt").read_text(encoding="utf-8-sig")


def emblems(text: str, key: str) -> dict[int, str]:
    """Each emblem's code and its art, from the icons (key visible) or the picker's buttons (key down)."""
    found = re.findall(key + r" = \"\[EqualTo_CFixedPoint\( ScriptContainer\.GetVariableValue\('te_io_em'\), '\(CFixedPoint\)(\d+)' \)\]\""
                       r"(?:(?!EqualTo_CFixedPoint).)*?texture = \"(gfx/[^\"]+)\"", text, re.S)
    return {int(code): path for code, path in found}


class SwitchTest(unittest.TestCase):
    """On by default, in an older save too (the owner, 2026-12-30); switched off, nothing runs."""

    def test_the_rule_is_on_by_default_and_in_an_older_save(self):
        rule = block(code("common/game_rules/extra_game_rules.txt"), "te_organizations_rule")
        self.assertIn("default = te_organizations_enabled", rule)
        self.assertEqual(" ".join(block(TRIGGERS, "te_io_on").split()),
                         "OR = { NOT = { has_game_rule = te_organizations_disabled } te_start_runs_organizations = yes }")

    def test_neither_start_in_this_repository_overrules_the_rule(self):
        path = "common/scripted_triggers/te_start_date_triggers.txt"
        for rel in (path, "companions/late_start_1946/" + path):
            self.assertEqual(block(code(rel), "te_start_runs_organizations").split(), ["always", "=", "no"], rel)

    def test_every_hook_asks_the_switch_first(self):
        hooks = re.findall(r"^(te_io_\w+) = \{", ON_ACTIONS, re.M)
        self.assertEqual(len(hooks), 8)
        for name in hooks:
            with self.subTest(hook=name):
                first = block(block(ON_ACTIONS, name), "trigger").split()[:3]
                self.assertEqual(first, ["te_io_on", "=", "no" if name == "te_io_off_on_action" else "yes"])

    def test_the_other_ways_in_ask_it_too(self):
        self.assertIn("te_io_on = yes", block(EFFECTS, "te_io_repair_after_civil_war"))
        for value in ("te_io_shown", "te_io_ready", "te_io_seats_now"):
            self.assertIn("te_io_on = yes", block(VALUES, value))
        alert = block(code("common/alert_types/te_system_alerts.txt"), "te_io_vote_open")
        self.assertRegex(alert, r"valid = \{\s*te_io_on = yes")

    def test_nothing_outside_calls_the_system(self):
        """The civil war hook alone, which asks the switch itself, and the Map Room, which only reads it."""
        calls = set()
        for folder in ("common", "events"):
            for path in (ROOT / folder).rglob("*.txt"):
                if "te_io_" in path.name:
                    continue
                text = path.read_text(encoding="utf-8-sig")
                if "te_io_" in text:
                    calls |= {(path.name, x) for x in re.findall(r"\b(te_io_\w+) = yes", re.sub(r"#[^\n]*", "", text))}
        self.assertEqual({c for c in calls if c[0] != "te_nation_generated_effects.txt"},
                         {("130_support_for_entry.txt", "te_io_on"), ("130_support_for_entry.txt", "te_io_has_door"),
                          ("133_members_deals.txt", "te_io_on"),
                          ("te_members_deals_triggers.txt", "te_io_on"),
                          ("te_neutrality_effects.txt", "te_io_seat_empty"),
                          ("te_civil_war_on_actions.txt", "te_io_repair_after_civil_war"),
                          ("te_civil_war_on_actions.txt", "te_io_si_repair_after_civil_war"),
                          ("08_zz_te_wonders.txt", "te_io_jp_alone"),
                          ("extra_decisions.txt", "te_io_sa_may_run"),  # a member has no program of its own (test_te_io_agency.py)
                          ("sr_ai_mission_budget_triggers.txt", "te_io_sa_may_run"),
                          ("te_orbital_debris_triggers.txt", "te_io_sa_shares"),  # its members keep their satellites
                          ("extra_treaty_articles.txt", "te_io_si_no_pact"), ("treaty_article_effects.txt", "te_io_si_member"),
                          ("treaty_article_effects.txt", "te_io_si_shield"), ("treaty_article_events.txt", "te_io_si_member"),
                          ("treaty_article_events.txt", "te_io_is_intel"),  # test_te_io_intel.py
                          ("te_air_war_effects.txt", "te_io_rc_accuse"), ("te_air_war_values.txt", "te_io_rc_member"),
                          ("te_journal_map_picks_generated.txt", "te_io_on"),
                          ("te_journal_map_sguis.txt", "te_io_on"),
                          ("te_journal_map_values.txt", "te_io_on"),
                          ("te_system_alerts.txt", "te_io_on"),
                          ("te_popup_setting_triggers.txt", "te_io_on"),
                          ("te_sanctions_triggers.txt", "te_io_play_no_attack")})  # which plays are no attack, one list for both


class ModifierTest(unittest.TestCase):
    PARTS = ("def", "trd", "con", "inf", "charter", "tin", "tout", "peace", "xdef", "xtrd", "xcon", "xfth", "std")

    def test_each_part_has_its_modifier_its_multiplier_and_its_call(self):
        refresh = block(EFFECTS, "te_io_refresh")
        for part in self.PARTS:
            with self.subTest(part=part):
                block(MODIFIERS, f"te_io_mod_{part}")
                self.assertIn(f"te_io_mult_{part} = {{ value = var:te_io_v_{part} }}", VALUES)
                self.assertIn(f"set_variable = {{ name = te_io_v_{part} value = 0 }}", refresh)
                self.assertIn(f"te_io_apply = {{ N = {part} }}", refresh)
                self.assertIn(f"te_io_mod_{part}", LOC)
        self.assertEqual(set(re.findall(r"^te_io_mod_(\w+) =", MODIFIERS, re.M)), set(self.PARTS) | {"grace", "gall", "pact", "gift", "lgc", "mystic", "poor"}
                         | {f"{part}{cause}" for part in ("lg", "xlg", "t") for cause in (1, 2, 3, 4, 6, 7, 8, 9, 10)} | {"lgl"}  # test_te_io_league.py
                         | {"lg5", "xlg5", "pmb", "pmh"}  # test_te_io_peace.py
                         | {f"rc{part}" for part in ("w", "p", "h", "d", "g", "f", "s", "t", "e1", "e2", "e3")}  # test_te_io_relief.py
                         | {"jpd", "jpg", "canal_open", *(f"jp{work}" for work in range(1, 7))}  # test_te_io_joint.py
                         | {"int"}  # test_te_io_intel.py
                         | {"dud", "dug"}  # DuesTest
                         | {"sam", "sah", "sai", "saj", "sag", "sap", "sagx", "sapx", "sr_moon_landing", "sr_probe", "sr_mars_landing"}
                         | {"rfm", "rfl", "rfb", *(f"rf{term}" for term in range(1, 7))})  # test_te_io_agency.py

    def test_the_windows_figures_are_the_modifiers(self):
        def figure(part, field):
            return float(re.search(rf"{field} = (-?[\d.]+)", block(MODIFIERS, f"te_io_mod_{part}")).group(1))

        def shown(name):
            return float(re.search(r"multiply = ([\d.]+)", block(VALUES, f"te_io_show_{name}")).group(1))

        for part, field, name, scale in (
                ("def", "unit_experience_gain_mult", "1_10", 100), ("def", "building_training_rate_mult", "1_10", 100),
                ("def", "country_diplomatic_play_maneuvers_add", "1_10", 1),
                ("trd", "state_trade_advantage_mult", "2_10", 100), ("trd", "state_trade_capacity_mult", "2_10", 100),
                ("con", "country_prestige_mult", "3_3", 100), ("con", "country_infamy_decay_mult", "3_5", 100),
                ("con", "country_improve_relations_speed_mult", "3_10", 100),
                ("std", "state_infrastructure_mult", "4_2", 100), ("std", "state_trade_capacity_mult", "4_2", 100),
                ("xdef", "country_diplomatic_play_maneuvers_add", "1_5", -1),
                ("xtrd", "state_trade_advantage_mult", "2_10", -100), ("xcon", "country_prestige_mult", "3_3", -100),
                ("charter", "country_authority_cost_add", "authority", 1)):
            with self.subTest(part=part, field=field):
                self.assertAlmostEqual(figure(part, field) * scale, shown(name))
        self.assertEqual(figure("inf", "country_influence_cost_add"), 1)

    def test_the_texts_figures_are_the_scripts(self):
        self.assertEqual(float(LOC["te_io_join_at_n"]), number(VALUES, "te_io_join_at"))
        price = " ".join(" ".join(block(VALUES, f"te_io_price_{part}").split()) for part in ("1", "2", "3", "rank"))
        self.assertIn("K = 3 } } } add = { value = scope:te_io_o.var:te_io_n subtract = 10 divide = 2 min = 0 max = 25 add = 50", price)  # consultation
        self.assertIn("K = 1 } } } add = { value = scope:te_io_o.var:te_io_n subtract = 3 multiply = 5 min = 0 add = 100", price)  # defense
        self.assertIn("K = 2 } } } add = { value = scope:te_io_o.te_io_strength multiply = 25 add = 50", price)  # trade, 75 at the usual strength
        self.assertRegex(price, r"rank_value:great_power \} value = 4 .*rank_value:major_power \} value = 2")
        self.assertIn("GetCustom('te_io_seat_t')", LOC["te_io_page_gives_tt"])
        # Accept names the page's own figure for us.
        self.assertIn("GetVariableValue('te_io_pq')", LOC["te_io_btn_accept_tt"])
        self.assertIn("#negative_value 100#! [concept_influence] and 5 more for each member past the third", LOC["te_io_seat_1"])
        self.assertIn("#negative_value 75#! [concept_influence] and 25 more for each 100% of strength", LOC["te_io_seat_2"])
        self.assertIn("#negative_value 50#! [concept_influence] and 1 more for every 2 members past the tenth, up to 75", LOC["te_io_seat_3"])
        refuse = block(EFFECTS, "te_io_refuse")
        self.assertEqual(re.findall(r"value = (-\d+)", refuse), ["-5", "-25"])
        self.assertIn("by #negative_value 5#!", LOC["te_io_refuse_tt"])
        self.assertIn("by #negative_value 25#!", LOC["te_io_refuse_bound_tt"])
        self.assertIn("months = 60", refuse)
        self.assertIn("value = 15", block(EFFECTS, "te_io_answer"))
        self.assertIn("#positive_value 15#!", LOC["te_io_answer_tt"])
        self.assertIn("value = -10 }", block(EFFECTS, "te_io_part_goodwill"))
        self.assertIn("#negative_value 10#! relations", LOC["te_io_u_7_2_tt"])
        self.assertIn("change_infamy = 5 ", block(EFFECTS, "te_io_leave"))
        self.assertIn("#negative_value 5#!", LOC["te_io_u_7_3_tt"])
        self.assertIn("te_io_breach_infamy = { value = 10 }", VALUES)
        self.assertIn("#negative_value 10#! [concept_infamy]", LOC["te_io_u_6_3_tt"])
        self.assertIn("value = -15 }", block(EFFECTS, "te_io_act_start"))
        self.assertIn("#negative_value 15#!", LOC["te_io_btn_act_tt"])
        self.assertEqual(number(VALUES, "te_io_act_months"), 60)
        self.assertIn("for five years", LOC["te_io_btn_act_tt"])
        self.assertEqual(number(VALUES, "te_io_found_min"), 2)

    def test_modifiers_are_set_where_root_is_the_country(self):
        """add_modifier reads its multiplier against ROOT, so only te_io_events.4 may size one; the teardown, where
        every figure is 0, adds none."""
        callers = {m.group(1) for m in re.finditer(r"^(\w+) = \{(?:(?!^\}).)*?te_io_refresh = yes", EFFECTS, re.M | re.S)}
        self.assertEqual(callers, {"te_io_teardown"})
        self.assertIn("te_io_refresh = yes", block(EVENTS, "te_io_events.4"))

    def test_the_teardown_refreshes_everyone_with_a_seat(self):
        """The refresh reads the switch, so with the rule off every figure is 0 and every modifier goes."""
        self.assertIn("te_io_refresh = yes", block(EFFECTS, "te_io_teardown"))
        self.assertIn("te_io_on = yes", block(EFFECTS, "te_io_refresh"))

    def test_the_teardown_takes_off_the_timed_modifier_too(self):
        self.assertIn("remove_modifier = te_io_forsaken", block(EFFECTS, "te_io_teardown"))

    def test_a_stale_draft_seats_nobody_who_is_gone(self):
        joined = block(EFFECTS, "te_io_activate").split("te_io_join = yes")[0]
        self.assertIn("is_country_alive = yes", joined)
        self.assertIn("te_io_may_sit = yes", joined)


class WordsTest(unittest.TestCase):
    def codes(self, name, var):
        return {int(c) for c in re.findall(rf"var:{var} \??= (\d+)", block(CUSTOM, name))}

    def test_every_name_the_script_can_pick_has_words(self):
        """te_io_name_pick: the region, 6 for the Arab League, 7 and 8 by circle, 9 for the
        world's standards, 10 in general. From 901
        on, the names of real organizations, which only a companion mod's start gives."""
        want = {100 * k + rg for k in PURPOSES for rg in PLACES} | {100 * k + 10 for k in PURPOSES}
        want |= {306, 307, 308, 409, 501, *range(601, 613), 701, 710, *range(801, 807), 810, *range(1101, 1106), 1109, 1110, *range(1201, 1206), 1209, 1210, *range(1301, 1306), 1309, 1310} | set(range(901, 918)) | {1000}
        self.assertEqual(self.codes("te_io_name", "te_io_nm"), want)
        self.assertEqual(self.codes("te_io_ev_name", "te_io_ev_nm"), want)
        self.assertEqual(self.codes("te_io_told_name", "te_io_nm"), want)

    def test_every_motion_has_words(self):
        self.assertEqual(set(re.findall(r"te_io_motion = \{ M = (\d) \}", EFFECTS + SGUIS)), set("1456789"))
        self.assertEqual(self.codes("te_io_motion_t", "te_io_mt"), set(range(1, 12)))  # 10: te_io_relief_effects.txt, 11: te_io_agency_effects.txt
        self.assertEqual(self.codes("te_io_past_motion_t", "te_io_mt"), set(range(1, 12)))
        self.assertEqual(self.codes("te_io_ev_what", "te_io_ev_mt"), set(range(1, 12)))
        self.assertEqual(self.codes("te_io_ask_what", "te_io_aqm"), set(range(1, 12)) - {2, 3})

    def test_every_key_the_custom_loc_picks_exists(self):
        for key in re.findall(r"localization_key = (\w+)", CUSTOM):
            self.assertIn(key, LOC)

    def test_a_notices_words_read_the_player_and_not_a_container(self):
        for name in ("te_io_ev_name", "te_io_ev_what", "te_io_told_name"):
            for key in re.findall(r"localization_key = (\w+)", block(CUSTOM, name)):
                self.assertNotIn("ScriptContainer", LOC[key], key)

    def test_every_message_sent_is_defined_and_worded(self):
        sent = set(re.findall(r"MSG = (te_io_msg_\w+)", EFFECTS)) | {"te_io_msg_concordat"}  # te_io_church_effects.txt
        sent |= {f"te_io_msg_{name}" for name in ("lapsed", "won_over", "cause_won")}  # te_io_league_effects.txt
        for how in re.findall(r"HOW = (\w+)", EFFECTS):  # te_io_tell_vote, in the feed or on screen
            sent |= {f"te_io_msg_{how}", f"te_io_msg_{how}_toast"}
        sent |= {"te_io_msg_appeal", "te_io_msg_host"}  # te_io_relief_effects.txt
        sent |= {f"te_io_msg_work_{name}" for name in ("done", "lost", "over", "gone")} | {"te_io_msg_land", "te_io_msg_forts"}  # te_io_joint_effects.txt
        sent |= {f"te_io_msg_{name}" for name in ("spy", "alarm", "leak", "leak_ours")}  # te_io_intel_effects.txt
        sent |= {"te_io_msg_question", "te_io_msg_council"}  # te_io_question_effects.txt
        sent |= {f"te_io_msg_{name}" for name in ("war_over", "great_war", "long_peace", "congress", "congress_kept", "congress_failed")}  # te_io_peace_effects.txt
        sent |= set(re.findall(r"MSG = (te_io_msg_rf_\w+)", code("common/scripted_effects/te_io_fund_effects.txt")))  # test_te_io_fund.py
        self.assertEqual(sent, set(re.findall(r"^(te_io_msg_\w+) =", MESSAGES, re.M)))
        for name in sent:
            for part in ("name", "desc", "tooltip"):
                self.assertIn(f"notification_{name}_{part}", LOC)

    def test_every_refusal_has_words(self):
        for key in set(re.findall(r"text = (te_io_\w+)(?![\w$])", TRIGGERS + SGUIS)):
            self.assertIn(key, LOC)


class ButtonsTest(unittest.TestCase):
    def ops(self, sgui):
        found = set()
        rules = GUI[GUI.index("type te_io_rules ="):]
        rules = rules[:rules.index("\n\t}\n")]  # its calls take the same scopes as te_io_act_sgui
        # Nor the choice on newcomers, whose calls take those of the founding page or of a name's button.
        rest = re.sub(r"GetScriptedGui\('te_io_auto_sgui'\)\]\"\s*\}.*?\"view_text\"", "", GUI.replace(rules, ""), flags=re.S)
        for call in re.findall(r"Execute\( (GuiScope[^\n]*?\.End) \)", rules if sgui == "te_io_rule_sgui" else rest):
            names = set(re.findall(r"AddScope\( '(\w+)'", call))
            op = re.search(r"\(CFixedPoint\)(\d+)", call)
            if names == set(block(SGUIS, sgui).split("saved_scopes = {")[1].split("}")[0].split()) and op:
                found.add(int(op.group(1)))
        return found

    def test_every_action_the_window_sends_is_answered(self):
        body = block(block(SGUIS, "te_io_act_sgui"), "effect")
        self.assertEqual(self.ops("te_io_act_sgui"), {int(x) for x in re.findall(r"scope:op = (\d+)", body)} | {2})
        self.assertEqual(self.ops("te_io_row_sgui"), {1, 2, 3, 4, 5})
        self.assertEqual(self.ops("te_io_ask_sgui"), {1, 2})
        self.assertEqual(self.ops("te_io_rule_sgui"), {n * 10 + i for n, count in RULES.items() for i in range(1, count + 1)})

    def test_the_founding_pages_choices(self):
        want = {1, 16, 17, 18, 19, 20, 41, *range(61, 71), *range(71, 77), 81, 82} | {10 + k for k in PURPOSES} | set(range(21, 26)) | set(range(31, 36)) | {100 + n for n in PARTS}
        self.assertEqual(self.ops("te_io_pick_sgui"), want)

    def test_the_window_never_previews_an_effect(self):
        """A button's effect creates and destroys containers; its tooltip says in words what it does."""
        self.assertNotIn("ExecuteTooltip", GUI)

    def test_no_ai_presses_a_button(self):
        self.assertEqual(SGUIS.count("ai_is_valid = { always = no }"), len(re.findall(r"^te_io_\w+ = \{", SGUIS, re.M)))


RULES = {1: 6, 2: 4, 3: 5, 4: 3, 5: 5, 6: 4, 7: 3, 8: 4, 9: 4, 10: 3, 11: 3, 12: 3, 13: 3, 14: 3, 15: 3, 16: 3, 17: 4, 18: 3}
# What each choice adds to an organization's strength, in percent; those of 4 and 5 for defense, of 12
# for trade and of 13 for consultation alone, and of 15 while the dues pay for strength.
STRENGTH = {(4, 2): -25, (4, 3): -25, (5, 1): -25, (5, 2): 10, (5, 3): 25, (5, 4): 50, (6, 2): 25, (6, 3): 25, (6, 4): 50,
            (7, 1): -25, (7, 3): 25, (10, 3): 25, (11, 2): 50, (11, 3): 100, (12, 2): 25, (12, 3): 50, (13, 2): 25, (13, 3): 50, (14, 2): 25, (14, 3): 50,
            (15, 2): 25, (15, 3): 50}


# The parts of each continent (te_io_lies_<n>), whose first digit is the continent's.
PARTS = [*range(11, 17), *range(21, 24), *range(31, 36), *range(41, 46)]
PLACES = [*range(1, 6), *PARTS]

# Every purpose, with the technology founding one takes and the part of a member's modifiers it sets.
PURPOSES = {1: ("multilateral_alliances", "def"), 2: ("international_exchange_standards", "trd"),
            3: ("multilateral_alliances", "con"), 4: ("railways", "std")}


class NewPurposeTest(unittest.TestCase):
    """Each place that lists the purposes one by one has them all. A new purpose fails here until it is everywhere
    (organizations.md, Adding a purpose)."""

    def lists(self, text, name, pattern):
        body = block(text, name)
        for k in PURPOSES:
            self.assertRegex(body, pattern.replace("#", str(k)), f"{name} leaves out purpose {k}")

    def test_the_script_lists_every_purpose(self):
        for text, name, pattern in (
                (EFFECTS, "te_io_draft", r"te_io_picked = \{ P = te_io_pk_# O = te_io_k_# \}"),
                (EFFECTS, "te_io_pick_kind", r"name = te_io_pk value = #\b"),
                (EFFECTS, "te_io_ai_found", r"name = te_io_pk value = #\b"),
                (TRIGGERS, "te_io_kind_open", r"te_io_kind_open_for = \{ K = # \}"),
                (TRIGGERS, "te_io_shares_purpose", r"scope:te_io_o = \{ te_io_does = \{ K = # \}"),
                (TRIGGERS, "te_io_outdone", r"te_io_outdone_in = \{ K = # \}"),
                (TRIGGERS, "te_io_pick_open", r"te_io_free_for = \{ K = # \}"),
                (VALUES, "te_io_pk_count", r"te_io_pk_#_now"),
                (SGUIS, "te_io_pick_sgui", r"te_io_pick_kind = \{ K = # \}")):
            with self.subTest(name=name):
                self.lists(text, name, pattern)
        count = block(VALUES, "te_io_purposes")
        self.assertEqual(len(re.findall(r"= te_io_is_\w+", count)), len(PURPOSES))
        for k, (tech, part) in PURPOSES.items():
            with self.subTest(purpose=k):
                self.assertIn(f"has_technology_researched = {tech} ", block(TRIGGERS, f"te_io_tech_for_{k}") + " ")
                self.assertIn(f"te_io_best = {{ N = {part} K = {k} }}", EFFECTS)
                block(VALUES, f"te_io_power_{k}")

    def test_the_window_and_its_words_have_every_purpose(self):
        for k, (tech, _) in PURPOSES.items():
            with self.subTest(purpose=k):
                self.assertIn(f"te_io_pk_{k}_now", GUI)
                self.assertIn(f"te_io_pick_kind_{k}_tt", GUI)
                self.assertIn(f"te_io_kind_{k}_t", LOC["te_io_kinds"])
                self.assertIn(f"te_io_gives_{k}_t", LOC["te_io_page_gives"])
                self.assertIn(f"te_io_offers_{k}_t", read("localization/english/te_miscellaneous_l_english.yml"))
                self.assertIn(f"te_io_seat_{k}", block(CUSTOM, "te_io_seat_t"))
                self.assertIn(f"te_io_word_{k}", block(CUSTOM, "te_io_word_t"))
                self.assertIn(f"te_io_word_{k}", block(CUSTOM, "te_io_ev_word_t"))

    def test_the_found_button_names_the_chosen_purposes_technology(self):
        """A line for each technology asked, each the one te_io_tech_for_<k> tests (Jake, 2027-01-02: it listed them all)."""
        self.assertIn("te_io_btn_tech = yes", block(SGUIS, "te_io_found_sgui"))
        flat = " ".join(block(TRIGGERS, "te_io_btn_tech").split())
        asked = [int(k) for k in re.findall(r"te_io_kind_open_for = \{ K = (\d+) \}", block(TRIGGERS, "te_io_kind_open"))]
        self.assertEqual(sorted(asked), sorted(int(k) for k in re.findall(r"te_io_picks_kind = \{ K = (\d+) \}", flat)))
        parts = re.split(r"(?=trigger_if = \{ limit = \{ (?:OR = \{ )?te_io_picks_kind)", flat)[1:]
        pairs = r"var:{} \?= (\d+) \}} (?:te_io_btn_tech_line = \{{ T = (\w+)|custom_tooltip = \{{ text = \w+ (\w+ = yes))"
        tests = {6: ("te_io_lg_tech", "te_io_lg_k"), 8: ("te_io_jp_tech", "te_io_jp_k")}
        sources = {6: code("common/scripted_triggers/te_io_league_triggers.txt"),
                   8: code("common/scripted_triggers/te_io_joint_triggers.txt")}
        for part in parts:
            for k in map(int, re.findall(r"te_io_picks_kind = \{ K = (\d+) \}", part)):
                with self.subTest(purpose=k):
                    if k in tests:
                        name, var = tests[k]
                        told = {(n, t or own) for n, t, own in re.findall(pairs.format(var), part)}
                        real = " ".join(block(sources[k], name).split())
                        wants = set(re.findall(rf"var:{var} \??= (\d+) (?:\}} )?(?:has_technology_researched = (\w+)|(?=te_io_jp_begins))", real))
                        wants = {(n, t or f"te_io_jp_begins_{n} = yes") for n, t in wants}
                        self.assertTrue(wants)
                        self.assertEqual(told, wants)
                    else:
                        tech = re.search(r"te_io_btn_tech_line = \{ T = (\w+) \}", part).group(1)
                        self.assertIn(f"has_technology_researched = {tech} ", block(TRIGGERS, f"te_io_tech_for_{k}") + " ")
        for tech in re.findall(r"te_io_btn_tech_line = \{ T = (\w+) \}", flat):
            self.assertEqual(LOC[f"te_io_need_tech_{tech}"], f"We have [GetTechnology('{tech}').GetName]")
        for key, n in (("collider", 5), ("reactor", 6)):
            self.assertIn(f"te_io_need_tech_{key}", flat)
            joint = sources[8]
            techs = re.findall(r"has_technology_researched = (\w+)", block(joint, f"te_io_jp_begins_{n}"))
            techs += re.findall(r"has_technology_researched = (\w+)", re.search(rf"^te_io_jp_leads_{n} = \{{.*?\}}", joint, re.M | re.S).group(0))
            self.assertEqual(re.findall(r"GetTechnology\('(\w+)'\)", LOC[f"te_io_need_tech_{key}"]), techs)

    def test_the_purposes_read_as_a_list(self):
        """Every mix of purposes, put together as the custom loc does."""
        words = {k: LOC[f"te_io_kind_{k}"] for k in PURPOSES}

        def told(have):
            out = ""
            for k in PURPOSES:
                for m in re.finditer(r"trigger = \{(.*)\}\s*localization_key = (\w+)", block(CUSTOM, f"te_io_kind_{k}_t")):
                    asks = [int(x) in have for x in re.findall(r"K = (\d)", m.group(1))]
                    head = m.group(1).split()[0]
                    if {"always": True, "NOT": not any(asks), "NOR": not any(asks), "OR": any(asks)}[head]:
                        out += re.sub(r"\$te_io_kind_(\d)\$", lambda x: words[int(x.group(1))],
                                      "" if m.group(2) == "te_io_blank" else LOC[m.group(2)])
                        break
            return out

        for bits in range(1, 2 ** len(PURPOSES)):
            have = [k for k in PURPOSES if bits >> (k - 1) & 1]
            names = [words[k] for k in have]
            want = names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1]
            self.assertEqual(told(have), want)


class StandardsTest(unittest.TestCase):
    """Purpose 4: the members adopt one standard of each kind, each some member's own."""
    KINDS = {1: "railways", 2: "electric_telegraph", 3: "steel_railway_cars", 4: "radio", 5: "computer_networks"}

    def test_every_kind_is_in_every_list(self):
        for name, text, pattern in (
                ("te_io_standard_adopt", EFFECTS, r"te_io_standard_put = \{ S = (\d) \}"),
                ("te_io_catch_up", EFFECTS, r"te_io_catch_up_one = \{ S = (\d) \}"),
                ("te_io_repair_after_civil_war", EFFECTS, r"te_io_standard_heir = \{ S = (\d) \}"),
                ("te_io_standard_any", TRIGGERS, r"te_io_standard_free = \{ S = (\d) \}"),
                ("te_io_standard_tech", TRIGGERS, r"te_io_standard_tech_(\d) = yes"),
                ("te_io_standard_kept", TRIGGERS, r"has_variable = te_io_sd_(\d)"),
                ("te_io_standard_vies", TRIGGERS, r"te_io_standard_vies_for = \{ S = (\d) \}"),
                ("te_io_standards", VALUES, r"has_variable = te_io_sd_(\d)"),
                ("te_io_standard_first", VALUES, r"te_io_standard_free = \{ S = (\d) \}"),
                ("te_io_standard_sgui", SGUIS, r"te_io_need_standard_(\d)")):
            with self.subTest(name=name):
                self.assertEqual([int(x) for x in re.findall(pattern, block(text, name))], list(self.KINDS))
        for s, tech in self.KINDS.items():
            self.assertIn(f"has_technology_researched = {tech}", block(TRIGGERS, f"te_io_standard_tech_{s}"))
            self.assertIn(f"GetTechnology('{tech}')", LOC[f"te_io_need_standard_{s}"])
            self.assertIn(f"GetTechnology('{tech}')", LOC[f"te_io_standard_{s}_tt"])
            self.assertIn(f"te_io_kept_{s}_line", GUI)
        self.assertEqual({int(x) for x in re.findall(r"'te_io_std', MakeScopeValue\( '\(CFixedPoint\)(\d)'", GUI)}, set(self.KINDS))

    def test_a_motion_names_the_standard_wherever_it_is_told(self):
        for name, var in (("te_io_rule_t", "te_io_ms"), ("te_io_ev_rule_t", "te_io_ev_ms"), ("te_io_ask_rule_t", "te_io_aqn")):
            found = re.findall(rf"var:{var} \?= (\d) \}}\s*localization_key = te_io_standard_(\d)_s", block(CUSTOM, name))
            self.assertEqual(found, [(str(s), str(s)) for s in self.KINDS], name)
        for name in ("te_io_ms", "te_io_tg"):
            self.assertIn(f"te_io_var_forget = {{ N = {name} }}", block(EFFECTS, "te_io_motion_end"))

    def test_the_texts_figures_are_the_modifiers(self):
        over, bearer = block(MODIFIERS, "te_io_changing_over"), block(MODIFIERS, "te_io_standard_bearer")
        self.assertIn("country_bureaucracy_mult = -0.05", over)
        self.assertIn("country_prestige_mult = 0.05", bearer)
        self.assertIn("te_io_changing_over months = 24", block(EFFECTS, "te_io_change_over"))
        self.assertIn("te_io_standard_bearer months = 120", block(EFFECTS, "te_io_standard_put"))
        for words in ("+5%#! [concept_prestige] for ten years", "-5%#! [concept_bureaucracy] for two years"):
            self.assertIn(words, LOC["te_io_sec_standards_tt"])
        self.assertIn("-5%#! [concept_bureaucracy] for two years", LOC["te_io_seat_4"])
        self.assertIn("of 5 standards", LOC["te_io_gives_4"])

    def test_a_newcomer_changes_over_once(self):
        """By invitation and by a vote. Not the founders, who have no standards yet, nor a country back after a revolution."""
        callers = re.findall(r"^(\w+) = \{(?:(?!^\}).)*?te_io_catch_up = yes", EFFECTS, re.M | re.S)
        self.assertEqual(set(callers), {"te_io_ask_in", "te_io_invite_accept", "te_io_motion_close"})

    def test_a_standard_older_than_the_campaign_costs_a_newcomer_nothing(self):
        """Only a companion mod's start marks one so. This mod never sets it."""
        one = block(EFFECTS, "te_io_catch_up_one")
        self.assertLess(one.index("NOT = { has_variable = te_io_sq_$S$ }"), one.index("te_io_change_over = yes"))
        self.assertNotIn("name = te_io_sq_", EFFECTS)

    def test_the_teardown_takes_every_copy_off(self):
        body = block(EFFECTS, "te_io_teardown")
        for name in ("te_io_changing_over", "te_io_standard_bearer"):
            self.assertRegex(body, rf"while = \{{\s*count = \d+\s*limit = \{{ has_modifier = {name} \}}\s*remove_modifier = {name}")

    def test_a_seat_for_standards_alone_is_free_and_opposes_nobody(self):
        self.assertNotIn("te_io_price_4", block(VALUES, "te_io_price"))
        self.assertNotIn("K = 4", block(TRIGGERS, "te_io_opposes"))
        self.assertIn("te_io_opposes = yes", block(SGUIS, "te_io_row_sgui"))
        self.assertIn("te_io_opposes = yes", block(EFFECTS, "te_io_ai_move"))


class PurposesTest(unittest.TestCase):
    """An organization has one purpose or several, and is for one continent or several."""

    def test_nothing_asks_for_its_first_purpose_alone(self):
        """te_io_k is the first; what a purpose does is asked by te_io_does, or a second one would do nothing."""
        effects = EFFECTS
        for name in ("te_io_name_pick", "te_io_name_parts", "te_io_name_build"):  # the first purpose names it
            effects = effects.replace(block(EFFECTS, name), "")
        for name, text in (("values", VALUES), ("effects", effects), ("guis", SGUIS)):
            self.assertEqual(re.findall(r"te_io_k [<>=]+ \d", text), [], name)

    def test_each_purpose_and_continent_is_copied_from_the_picks(self):
        draft = block(EFFECTS, "te_io_draft")
        for n in (1, 2, 3):
            self.assertIn(f"te_io_picked = {{ P = te_io_pk_{n} O = te_io_k_{n} }}", draft)
            for piece in ("gives", "offers", "acts"):
                self.assertEqual(LOC[f"te_io_{piece}_{n}_s"], f"$te_io_{piece}_{n}$ ")
        for n in PLACES:
            self.assertIn(f"te_io_picked = {{ P = te_io_pr_{n} O = te_io_rg_{n} }}", draft)

    def test_the_places_read_as_a_sentence(self):
        def line(on):
            out = ""
            for name in re.findall(r"GetCustom\('(te_io_region_\d+_t)'\)", LOC["te_io_for_where"]):
                for trigger, key in re.findall(r"trigger = \{ (.*?) \}\s+localization_key = (\w+)", block(CUSTOM, name)):
                    met = any(int(r) in on for r in re.findall(r"te_io_region_on = \{ R = (\d+) \}", trigger))
                    if not met or "always" in trigger:
                        out += LOC[key]
                        break
            return LOC["te_io_for_regions"] + out
        self.assertEqual(line({2}), "countries in the Americas")
        self.assertEqual(line({1, 2}), "countries in Europe and the Americas")
        self.assertEqual(line({2, 4, 5}), "countries in the Americas, Asia and Oceania")
        self.assertEqual(line({1, 23, 41}), "countries in Europe, South America and the Middle East")
        self.assertEqual(line({15, 31}), "countries in the Balkans and North Africa")
        self.assertEqual(line({5}), "countries in Oceania")

    def test_the_parts_hold_every_land_region_once_and_on_its_own_continent(self):
        """Read as script would: a state's strategic region, with the few states moved between parts."""
        parsed = json.loads(read("vanilla_parsed/common/strategic_regions.json"))
        regions = {name: set(re.findall(r"STATE_[A-Z_]+", json.dumps(body))) for name, body in parsed.items()}
        land = {name: states for name, states in regions.items() if len(states) > 1 and name != "region_oceania"}
        held = {}
        for n in PARTS:
            body = block(TRIGGERS, f"te_io_lies_{n}")
            outside = set(re.findall(r"STATE_[A-Z_]+", body[body.index("NOR = {"):])) if "NOR = {" in body else set()
            inside = set(re.findall(r"STATE_[A-Z_]+", body.split("NOR = {")[0]))
            for name in re.findall(r"sr:(\w+)", body):
                inside |= land[name]
            self.assertLessEqual(outside, inside)
            for state in inside - outside:
                self.assertNotIn(state, held)
                held[state] = n
        self.assertEqual(set(held), set().union(*land.values()))
        text = read("common/geographic_regions/te_formable_regions_generated.txt")
        for continent, name in ((1, "europe"), (3, "africa")):
            want = set(re.findall(r"STATE_[A-Z_]+", block(text, f"geographic_region_united_{name}")))
            self.assertEqual({s for s, n in held.items() if n // 10 == continent}, want)

    def test_every_place_has_its_button_its_name_and_its_pick(self):
        for n in PLACES:
            self.assertIn(f"\n\t\tte_io_home_in = {{ R = {n} }}\n", block(TRIGGERS, "te_io_home_state"))
            self.assertIn(f"has_variable = te_io_rg_{n}\n", block(TRIGGERS, "te_io_one_region"))
            self.assertIn(f"te_io_pr_{n}_now", GUI)
            for key in ("pick_region_{}", "pick_region_{}_tt", "region_adj_{}", "region_of_{}", "nm_1{:02}", "nm_2{:02}", "nm_3{:02}"):
                self.assertIn("te_io_" + key.format(n), LOC)
        for n in PARTS:
            self.assertIn(f"te_io_var_forget = {{ N = te_io_pr_{n} }}", block(EFFECTS, f"te_io_parts_forget_{n // 10}"))


class NamesTest(unittest.TestCase):
    """A name built from a form, a body and a place, and the emblem."""
    PLACE = {"f": "France", "ns": "Paris", "nu": "French"}

    def text(self, prefix, key, var):
        """What a key says, for te_io_np and the rest as given."""
        def custom(m):
            name = m.group(1)
            for trigger, picked in re.findall(r"trigger = \{ (.*?) \}\s+localization_key = (\w+)", block(CUSTOM, name)):
                if all(var[v] == int(n) for v, n in re.findall(rf"var:te_io_{prefix}(\w+) \?= (\d+)", trigger)):
                    return self.text(prefix, picked, var)
            self.fail((name, var))
        out = re.sub(r"\$(\w+)\$", lambda m: self.text(prefix, m.group(1), var), LOC[key])
        out = re.sub(r"\[\w+\.GetCustom\('(\w+)'\)\]", custom, out)
        out = re.sub(rf"\[[\w.]+\('te_io_{prefix}f'\)\.GetCountry\.GetAdjectiveNoFormatting\]", "French", out)
        return re.sub(rf"\[[\w.]+\('te_io_{prefix}(\w+)'\)[\w.]+\]", lambda m: self.PLACE[m.group(1)], out)

    def test_every_name_reads(self):
        for prefix in ("", "ev_"):
            say = lambda form, body, place, k=1, rg=1: self.text(
                prefix, f"te_io_{prefix}nq_{form}", {"nb": body, "nl": place, "k": k, "rg": rg})
            self.assertEqual(say(1, 2, 3, rg=3), "African Union")
            self.assertEqual(say(1, 9, 2), "Paris Pact")
            self.assertEqual(say(2, 1, 3), "Council of Europe")
            self.assertEqual(say(2, 7, 5), "Commonwealth of Nations")
            self.assertEqual(say(2, 3, 1), "League of France")
            self.assertEqual(say(3, 4, 3, k=2), "European Economic Community")
            self.assertEqual(say(4, 6, 3, rg=2), "Organization of American States")
            for form in range(1, 5):
                for body in range(1, 14):
                    for place in range(1, 6):
                        self.assertNotRegex(say(form, body, place), r"[\[$]|  ")
            self.assertEqual(say(1, 1, 11, k=8), "Suez Canal Council")
            self.assertEqual(say(2, 6, 13, k=8), "Organization of the Channel Tunnel")
            self.assertEqual(say(3, 1, 12, k=8), "Panama Canal Works Council")
            for work in range(1, 7):
                self.assertIn(LOC[f"te_io_jp_c_{work}"], say(1, 1, 10 + work, k=8))
                self.assertIn(LOC[f"te_io_jp_c_{work}"], say(2, 1, 10 + work, k=8))

    def test_a_joint_project_is_named_for_its_work_and_never_for_its_states(self):
        self.assertRegex(block(EFFECTS, "te_io_name_parts"),
                         r"te_io_is_joint = yes \}\s+set_variable = \{\s+name = te_io_nl\s+value = \{\s+value = var:te_io_jp\s+add = 10")
        picked = block(EFFECTS, "te_io_name_picked")
        self.assertIn("NOT = { var:te_io_qp = 6 }", picked)
        self.assertRegex(picked, r"var:te_io_nl > 10\s+var:te_io_np = 4\s+\}\s+set_variable = \{ name = te_io_np value = 1 \}")

    def test_a_notice_is_told_every_part(self):
        told = set(re.findall(r"te_io_ev_copy = \{ N = (\w+) \}", block(EFFECTS, "te_io_ev_set")))
        self.assertEqual(told, {"np", "nb", "nl", "ns", "nu", "mr", "mv", "ms", "lg", "lg_f", "rck", "ch", "vt"})

    def test_a_text_that_stays_open_reads_the_same_names(self):
        """te_io_told_*: te_io_ev_*'s rows, read from the organization in the country's te_io_told."""
        rows = lambda name: re.findall(r"trigger = \{ (.*?) \}\s+localization_key = (\w+)", block(CUSTOM, name))
        for part in ("name", "body_t", "word_t", "adj_t", "of_t", "states_t"):
            want = [(f"var:te_io_told ?= {{ {t.replace('te_io_ev_', 'te_io_')} }}", key.replace("te_io_ev_", "te_io_told_"))
                    for t, key in rows(f"te_io_ev_{part}")]
            self.assertEqual([r for r in rows(f"te_io_told_{part}") if r[0] != "always = yes"], want)
        for key in [k for k in LOC if k.startswith("te_io_told_") and k != "te_io_told_nm_none"]:
            want = LOC[key.replace("told", "ev")].replace("te_io_ev_", "te_io_told_").replace("GetPlayer", "ROOT.GetCountry")
            self.assertEqual(LOC[key], want)
            for var in re.findall(r"Var\('(\w+)'\)", LOC[key]):
                self.assertIn(f"te_io_var_forget = {{ N = {var} }}", block(EFFECTS, "te_io_ask_forget"))

    def test_every_text_about_one_organization_names_it(self):
        for key in LOC:
            if re.fullmatch(r"te_io_ask_vote_\w+_proposal_(notification|accepted|declined)_desc|te_io_events\.\d+\.d|te_io_ask_struck_\w+_tt", key):
                self.assertRegex(LOC[key], r"GetCustom\('te_io_(told|ev)_name'\)", key)
        sent = "\n".join(p.read_text(encoding="utf-8-sig") for p in sorted((ROOT / "common/scripted_effects").glob("te_io*.txt")))
        for n in (2, 11, 15):
            self.assertRegex(sent, rf"te_io_ev_carry = yes\s+trigger_event = \{{ id = te_io_events\.{n} \}}")

    def test_the_buttons_match_their_codes(self):
        """Every form, body, place and emblem the window offers, and an art file for each emblem."""
        ops = {int(n) for n in re.findall(r"onclick = \"\[ScriptedGui\.Execute\( GuiScope\.SetRoot\( GetPlayer\.MakeScope \)"
                                          r"\.AddScope\( 'op', MakeScopeValue\( '\(CFixedPoint\)(\d+)' \) \)\.AddScope\( 'te_io_o', "
                                          r"ScriptContainer\.MakeScope \)\.End \)", GUI)}
        ops -= {20}  # te_io_auto_sgui's As Elsewhere
        self.assertEqual(ops, {10, *range(11, 15), *range(21, 34), *range(41, 47), *(50 + code for code in emblems(GUI[GUI.index("type te_io_name_button ="):], "down"))})

    def test_every_emblem_is_drawn_offered_named_and_counted(self):
        """The same codes and art on the page, in the picker, in the texts and in te_io_em_room."""
        drawn = emblems(GUI[GUI.index("type te_io_emblem ="):GUI.index("type te_io_name_button =")], "visible")
        own = {code: path for code, path in drawn.items() if code > 100}
        self.assertEqual(emblems(GUI[GUI.index("type te_io_name_button ="):], "down"), own)
        self.assertEqual(len(set(own.values())), len(own))
        self.assertEqual({int(n) for n in re.findall(r"te_io_emblem_(\d+)_tt", " ".join(LOC))}, set(own))
        rooms = {int(n): int(room) for n, room in re.findall(r"var:te_io_em > (\d+)\s+var:te_io_em < \d+\s+\}\s+value = (\d+)", EMBLEM_VALUES)}
        for base in {code // 100 * 100 for code in own}:
            group = sorted(code for code in own if code // 100 * 100 == base)
            self.assertEqual(group, list(range(base + 1, base + 1 + rooms.get(base, 12))))
            self.assertEqual(len({own[code].rsplit("/", 1)[1].split("_")[0] for code in group}), 1)

    def test_an_organization_for_several_purposes_has_the_emblems_of_each(self):
        """The page shows them, and the pick stands (te_io_em_offered). Purpose 1 is always the first where it is one."""
        offered = (ROOT / "common/scripted_triggers/te_io_emblem_triggers.txt").read_text(encoding="utf-8-sig")
        picker = GUI[GUI.index("### The emblems of each purpose"):]
        for k in (2, 3, 4):
            self.assertIn(f"te_io_em_also = {{ K = {k} LOW = {k}00 HIGH = {k + 1}00 }}", offered)
            self.assertIn(f"'(CFixedPoint){k}' ), ScriptContainer.HasVariable('te_io_k_{k}') )]", picker)

    def test_whatever_sets_an_emblem_sets_one_that_is_drawn(self):
        drawn = emblems(GUI[GUI.index("type te_io_emblem ="):GUI.index("type te_io_name_button =")], "visible")
        for folder in ("common", "companions"):
            for path in (ROOT / folder).rglob("scripted_effects/*.txt"):
                for code in re.findall(r"name = te_io_em value = (\d+)", path.read_text(encoding="utf-8-sig")):
                    self.assertIn(int(code), drawn, path.name)

    def test_no_start_gives_two_organizations_one_emblem(self):
        for start in ("late_start_1946", "modern_start_2026"):
            text = "".join(p.read_text(encoding="utf-8-sig") for p in sorted((ROOT / "companions" / start).rglob("scripted_effects/*.txt")))
            codes = re.findall(r"name = te_io_em value = (\d+)", text)
            self.assertGreater(len(codes), 5)
            self.assertEqual(len(codes), len(set(codes)), start)

    @unittest.skipUnless((ROOT / "gfx/interface/icons").is_dir(), "checkout has no gfx/ (CI's main job)")
    def test_every_emblem_has_its_art(self):
        for path in emblems(GUI[GUI.index("type te_io_emblem ="):GUI.index("type te_io_name_button =")], "visible").values():
            if "organization_icons" in path or "un_icons" in path or "luminaries_icons" in path:
                self.assertTrue((ROOT / path).exists(), path)


class RulesTest(unittest.TestCase):
    """The eighteen rules of an organization, te_io_u_1 to te_io_u_18."""

    def test_every_option_is_named_and_told(self):
        for n, count in RULES.items():
            self.assertIn(f"te_io_u_{n}_tt", LOC)
            for i in range(1, count + 1):
                self.assertIn(f"te_io_u_{n}_{i}", LOC)
                self.assertIn(f"te_io_u_{n}_{i}_tt", LOC)
                self.assertEqual(LOC[f"te_io_rule_{n}_{i}"], f" $te_io_u_{n}$ to $te_io_u_{n}_{i}$")
                for name, rule, choice, key in (
                    ("te_io_rule_t", "te_io_mr", "te_io_mv", "te_io_rule_{}_{}"),
                    ("te_io_prop_t", "te_io_mr", "te_io_mv", "te_io_u_{}_{}"),
                    ("te_io_prop_tt_t", "te_io_mr", "te_io_mv", "te_io_u_{}_{}_tt"),
                    ("te_io_was_t", "te_io_mr", f"te_io_u_{n}", "te_io_u_{}_{}"),
                    ("te_io_ev_rule_t", "te_io_ev_mr", "te_io_ev_mv", "te_io_rule_{}_{}"),
                    ("te_io_ask_rule_t", "te_io_aqr", "te_io_aqv", "te_io_rule_{}_{}"),
                ):
                    self.assertRegex(block(CUSTOM, name), rf"var:{rule} \?= {n} var:{choice} \?= {i} \}}\s+localization_key = {key.format(n, i)}\n")

    def test_an_organization_without_rules_gets_all_of_them(self):
        """A start date's, and one of a save from before the rules."""
        self.assertIn("te_io_rules_usual = yes", block(EFFECTS, "te_io_rules_fill"))
        fill = {int(n): int(d) for n, d in re.findall(r"N = (\d+) D = (\d)", block(EFFECTS, "te_io_rules_usual") + block(EFFECTS, "te_io_rules_late"))}
        self.assertEqual(set(fill), set(RULES))
        for n, d in fill.items():
            self.assertLessEqual(d, RULES[n])

    def test_the_goals_of_a_land_call_are_the_uns(self):
        """te_io_att_takes against the mandate's own list, so the two agree on what a war for land is."""
        mine = set(re.findall(r"TYPE = (\w+)", block(TRIGGERS, "te_io_att_takes")))
        self.assertTrue(mine)
        un = set()
        for path in ("un_force_triggers", "un_mandate_triggers"):
            un |= set(re.findall(r"\bTYPE = (\w+)", code(f"common/scripted_triggers/{path}.txt")))
        self.assertLessEqual(mine, un)


class HomeSoilTest(unittest.TestCase):
    """Rule 4's third choice (the owner, 2026-12-31): an attack on home soil calls at once, one on a colony never."""

    def test_what_is_asked_of_the_country_itself(self):
        """te_io_att_ends names only goals on a whole country; a demand for a state may be for a colony."""
        kinds = json.loads(Path("vanilla_parsed/lookup/war_goal_types.json").read_text(encoding="utf-8"))
        ends = re.findall(r"TYPE = (\w+)", block(TRIGGERS, "te_io_att_ends"))
        self.assertIn("annex_country", ends)
        for name in ends:
            if not name.startswith("te_"):
                self.assertEqual(kinds[name]["body"][1]["target_type"][1], "country", name)

    def test_the_capital_alone_proves_nothing(self):
        """The engine marks the capital as a war's target for any demand on the country."""
        struck = " ".join(block(TRIGGERS, "te_io_soil_struck").split())
        self.assertIn("any_scope_state = { is_capital = no te_io_soil = yes is_target_of_wargoal = scope:te_io_att }", struck)
        self.assertIn("NOT = { any_scope_state = { is_capital = no is_target_of_wargoal = scope:te_io_att } }", struck)

    def test_a_war_asks_again_once_its_demands_can_be_read(self):
        opened = " ".join(block(code("common/on_actions/te_io_on_actions.txt"), "te_io_war_opened").split())
        self.assertIn("limit = { has_variable = te_io_pa } trigger_event = { id = te_io_events.6 days = 1 }", opened)
        self.assertIn("te_io_soil_struck = yes", block(TRIGGERS, "te_io_covers"))

    def test_joining_during_a_war_calls_nobody(self):
        self.assertIn("te_io_sat_then = yes", block(EFFECTS, "te_io_call"))
        note = block(EFFECTS, "te_io_attack_note")
        self.assertLess(note.index("clear_variable_list = te_io_pn"), note.index("add_to_variable_list = { name = te_io_pn"))
        opened = block(code("common/on_actions/te_io_on_actions.txt"), "te_io_play_opened")
        self.assertLess(opened.index("te_io_attack_note = yes"), opened.index("te_io_call = yes"))
        self.assertIn("clear_variable_list = te_io_pn", block(EFFECTS, "te_io_attack_over"))

    def test_an_earlier_war_outlasts_a_later_play(self):
        again = block(EFFECTS, "te_io_call_again")
        self.assertEqual(again.count("random_diplomatic_play = {"), 2)
        self.assertLess(again.index("te_io_pa value = scope:te_io_att"), again.index("te_io_attack_over = yes"))

    def test_all_agree_when_all_lean_for_it(self):
        chance = " ".join(block(VALUES, "te_io_yes_chance").split())
        self.assertTrue(chance.endswith("limit = { scope:te_io_o.var:te_io_mx >= 1000 te_io_opinion >= te_io_lean_at } value = 100 }"), chance)
        self.assertIn("value = 1000", block(VALUES, "te_io_mul_for"))

    def test_it_keeps_to_every_region_the_organization_has(self):
        self.assertIn("te_io_home_state = yes", block(TRIGGERS, "te_io_state_home"))
        self.assertIn("has_variable = te_io_hr", block(TRIGGERS, "te_io_state_home"))
        self.assertEqual({int(n) for n in re.findall(r"R = (\d+)", block(TRIGGERS, "te_io_home_state"))}, set(PLACES))
        # Only a start's named regions count land that isn't incorporated.
        self.assertIn("OR = { is_incorporated = yes scope:te_io_o = { has_variable = te_io_hr } } te_io_state_home = yes",
                      " ".join(block(TRIGGERS, "te_io_soil").split()))
        # And the page names each of them.
        named = re.findall(r"te_io_soil_(\d+)_t'", LOC["te_io_u_4_3_here_tt"])
        self.assertEqual(sorted(map(int, named)), sorted(PLACES))
        words = code("common/customizable_localization/te_io_custom_loc.txt")
        for n in PLACES:
            self.assertIn(f"te_io_region_on = {{ R = {n} }}", block(words, f"te_io_soil_{n}_t"))
            self.assertIn(f"$te_io_pick_region_{n}$", LOC[f"te_io_soil_{n}"])


class AiRuleTest(unittest.TestCase):
    def test_an_ai_moves_only_what_the_votes_might_carry(self):
        for name in ("te_io_ai_motion", "te_io_ai_rule_move"):
            body = block(EFFECTS, name)
            self.assertLess(body.index("te_io_forecast = yes"), body.index("te_io_margin_best >= 0"), name)
            self.assertLess(body.index("te_io_motion_kind = { M ="), body.index("te_io_forecast = yes"), name)
            self.assertIn("te_io_motion_kind = { M = 0 }", body[body.index("else = {"):], name)
        dropped = block(EFFECTS, "te_io_ai_rule_move")
        for var in ("te_io_mr", "te_io_mv", "te_io_mg", "te_io_wx"):
            self.assertIn(f"te_io_var_forget = {{ N = {var} }}", dropped[dropped.index("else = {"):])
        # its motions against a country, and embargoes, go through it
        move = block(EFFECTS, "te_io_ai_move")
        self.assertNotIn("te_io_motion = { M", move)
        self.assertEqual(move.count("te_io_ai_motion = { M = 7 }"), 3)

    def test_the_rule_an_ai_moves_outlasts_the_draw(self):
        """Its number was saved as a scope in the random_list, so each AI motion on a rule had none (2026 test game, 2026-12-28)."""
        body = block(EFFECTS, "te_io_ai_rule")
        draw, rest = body.split("save_scope_value_as = { name = te_io_rn value = scope:te_io_o.var:te_io_mr }")
        self.assertEqual(re.findall(r"name = te_io_mr value = (\d+)", draw), ["11", "12", "13"])
        self.assertIn("te_io_ai_rule_move = yes", rest)

    def test_a_motion_that_lost_its_rule_is_dropped(self):
        self.assertRegex(block(EFFECTS, "te_io_rules_fill"),
                         r"var:te_io_mt \?= 6\s+NOT = \{ has_variable = te_io_mr \}\s+\}\s+te_io_motion_end = yes")


class RulesReadTest(unittest.TestCase):
    """Anyone can read the rules in force (the owner, 2026-12-28): buttons that are all disabled show none pressed."""

    def test_the_list_has_every_rule_and_every_choice(self):
        start = GUI.index("type te_io_rules_read =")
        read = GUI[start:GUI.index("\n\t}\n", start)]
        for n, count in RULES.items():
            self.assertIn(f'tooltip = "te_io_now_{n}_tt"', read)
            for suffix in ("", "_tt"):
                self.assertIn(f"GetCustom('te_io_now_{n}{suffix}_t')", LOC["te_io_now_%d_tt" % n] if suffix else read)
                found = re.findall(r"\?= (\d) \}\s+localization_key = (\w+)", block(CUSTOM, f"te_io_now_{n}{suffix}_t"))
                if n == 3:  # a fund's votes go by contribution (test_te_io_fund.py)
                    self.assertEqual(found.pop(0), ("4", f"te_io_rf_votes{suffix}"))
                self.assertEqual(found, [(str(i), f"te_io_u_{n}_{i}{suffix}") for i in range(1, count + 1)])
        self.assertEqual({int(n) for n in re.findall(r"te_io_rule_is = \{ N = (\d+) \}", TRIGGERS)}, set(RULES))

    def test_a_motion_names_its_rule_in_the_box_and_beside_the_rule(self):
        """The box said "change a rule." and no more in the owner's game (2026-12-28): the widget's own text calls the words."""
        for key in ("te_io_page_motion", "te_io_page_motion_rule", "te_io_past_line"):
            self.assertIn("GetCustom('te_io_rule_t')", LOC[key])
        self.assertNotIn("GetCustom", LOC["te_io_motion_6"])
        shown = re.findall(r"ScriptValue\('te_io_prop'\), '\(CFixedPoint\)([1-9]\d*)'", GUI)
        self.assertEqual(sorted(map(int, shown)), sorted(RULES))

    def test_a_little_comes_before_the_harsher_choices(self):
        self.assertEqual(re.findall(r'text = "te_io_u_5_(\d)"', GUI), ["1", "5", "2", "3", "4"])


class StrengthTest(unittest.TestCase):
    """The rules set an organization's strength, and the charter's levels are gone (the owner, 2026-12-28)."""

    def test_the_hovers_figures_are_the_scripts(self):
        body = " ".join(block(VALUES, "te_io_strength_raw").split())
        found = {}
        for n, i, x in re.findall(r"limit = \{ var:te_io_u_(\d+) \?= (\d) \} add = (-?[\d.]+)", body):
            found[int(n), int(i)] = round(float(x) * 100)
        self.assertEqual(found.pop((10, 1)), -25)  # defense alone
        self.assertEqual(found, STRENGTH)
        self.assertIn("takes away #negative_value 25%#! strength", LOC["te_io_u_10_1_tt"])
        for n, count in RULES.items():
            for i in range(1, count + 1):
                said = re.search(r"(Adds|Takes away) #\w+ (\d+)%#! strength", LOC[f"te_io_u_{n}_{i}_tt"])
                self.assertEqual(int(said.group(2)) * (1 if said.group(1) == "Adds" else -1) if said else 0, STRENGTH.get((n, i), 0), (n, i))
        gain = block(EFFECTS, "te_io_rule_gain")
        self.assertEqual({int(n) for n in re.findall(r"N = (\d+)", gain)}, {n for n, _ in STRENGTH} | {16})  # 16 says whether 15 pays for it

    def test_past_two_hundred_each_rule_adds_less(self):
        """No cutoff (the owner, 2027-01-02): the sum counts in full to 200%, then by less and less."""
        bodies = [" ".join(block(VALUES, name).split()) for name in ("te_io_strength", "te_io_strength_next")]
        self.assertEqual(bodies[1].replace("te_io_strength_next_raw", "te_io_strength_raw"), bodies[0])  # a motion's gain by the same curve
        self.assertNotIn("max", bodies[0])
        low, knee, top, over, add = map(float, re.search(
            r"min = ([\d.]+) if = \{ limit = \{ te_io_strength_raw > ([\d.]+) \} value = ([\d.]+) subtract = \{ value = ([\d.]+) "
            r"divide = \{ value = te_io_strength_raw add = ([\d.]+) \}", bodies[0]).groups())

        def strength(total):
            return round(100 * (top - over / (total / 100 + add))) if total > 100 * knee else max(total, 100 * low)

        self.assertEqual([strength(x) for x in (0, 50, 100, 200, 250, 300, 350, 550)], [50, 50, 100, 200, 243, 275, 300, 362])
        steps = [strength(x + 25) - strength(x) for x in range(200, 550, 25)]
        self.assertEqual(steps, sorted(steps, reverse=True))
        self.assertGreater(steps[-1], 0)
        self.assertIn("te_io_show_strength", LOC["te_io_fact_strength_v"])
        self.assertIn('text = "te_io_draft_strength"', GUI)

    def test_the_usual_rules_are_a_hundred(self):
        usual = {int(n): int(d) for n, d in re.findall(r"N = (\d+) D = (\d)", block(EFFECTS, "te_io_rules_usual"))}
        self.assertEqual(sum(STRENGTH.get(c, 0) for c in usual.items() if c != (6, 2)), 0)

    def test_new_ones_forgive_an_attack_and_a_starts_do_not(self):
        usual = " ".join(block(EFFECTS, "te_io_rules_usual").split())
        self.assertIn("if = { limit = { te_past_start_date = yes } te_io_rule_fill = { N = 6 D = 1 } } "
                      "else = { te_io_rule_fill = { N = 6 D = 2 } }", usual)

    def test_a_charter_becomes_shared_authority(self):
        """An older save's, and a start's, which sets te_io_d on the draft; nothing else reads it."""
        end = block(EFFECTS, "te_io_charter_end")
        self.assertIn("set_variable = { name = te_io_u_11 value = var:te_io_d }", end)
        self.assertIn("remove_variable = te_io_d", end)
        for text in (VALUES, TRIGGERS, SGUIS, EFFECTS.replace(end, "")):
            self.assertNotRegex(text, r"te_io_d\b")
        fill = block(EFFECTS, "te_io_rules_fill")
        self.assertLess(fill.index("te_io_charter_end = yes"), fill.index("te_io_rules_usual = yes"))
        self.assertIn("te_io_charter_end = yes", block(EFFECTS, "te_io_rules_late"))
        begin = block(EFFECTS, "te_io_activate")
        self.assertLess(begin.index("te_io_rules_late = yes"), begin.index("te_io_join = yes"))

    def test_the_tariffs_are_the_trade_laws(self):
        laws = json.loads((ROOT / "vanilla_parsed/common/laws.json").read_text(encoding="utf-8"))
        laws = laws.get("entities", laws)
        for law, into, out in (("law_free_trade", 0, 0), ("law_mercantilism", 50, 20), ("law_protectionism", 50, 50)):
            said = laws[law][1]["modifier"][1]
            self.assertEqual((float(said.get("state_tariff_import_add", ["=", 0])[1]) * 100,
                              float(said.get("state_tariff_export_add", ["=", 0])[1]) * 100), (into, out), law)
        self.assertIn("add = 50", block(VALUES, "te_io_tariff_in"))
        self.assertEqual(re.findall(r"add = (\d+)", block(VALUES, "te_io_tariff_out")), ["20", "50"])


class ReasonsTest(unittest.TestCase):
    """A row's hover names each reason a country wants in or out (the owner, 2026-12-28)."""

    def reasons(self):
        """Those of a stance; the Church's own (N = ch...) are test_te_io_church.py's."""
        return [x for x in re.findall(r"te_io_why = \{ N = (\w+) V = (\w+) \}", block(EFFECTS, "te_io_row")) if not x[0].startswith("ch")]

    def test_the_hover_adds_up_to_the_stance(self):
        found = set()
        for part in re.findall(r"te_io_st_\w+", block(VALUES, "te_io_stance")):
            inner = re.findall(r"te_io_why_\w+", block(VALUES, part)) if part in (
                "te_io_st_need", "te_io_st_against", "te_io_st_terms") else [part]
            found |= set(inner)
        self.assertEqual(sorted(v for _, v in self.reasons()), sorted(found))
        self.assertEqual(set(re.findall(r"^(te_io_why_\w+) = \{", VALUES, re.M)), {v for v in found if "_why_" in v})

    def test_every_reason_has_its_line(self):
        for name, _ in self.reasons():
            self.assertIn(f"GetCustom('te_io_why_{name}_t')", LOC["te_io_why_all"])
            for key in re.findall(r"localization_key = (\w+)", block(CUSTOM, f"te_io_why_{name}_t")):
                self.assertIn(key, LOC)
                if key != "te_io_motion_0":
                    self.assertIn(f"GetVariableValue('te_io_why_{name}')", LOC[key])

    def test_the_usual_door_is_neutral_and_never_counts_the_world(self):
        door = block(VALUES, "te_io_door")
        self.assertNotIn("te_io_u_1 = 2", door)
        self.assertRegex(block(VALUES, "te_io_why_door"), r"NOT = \{ te_io_door = 0 \}")
        # An open door and another's invitation leave a country equally without a say (the owner, 2026-12-28).
        no_say = " ".join(door.split("value = -5")[0].split())
        self.assertIn("te_io_u_1 = 1", no_say)
        self.assertIn("te_io_u_1 = 5 NOT = { scope:te_io_o.var:te_io_f ?= { this = scope:te_io_c } }", no_say)
        self.assertEqual(door.replace("te_io_u_1", "te_io_mv"), block(VALUES, "te_io_door_new"))


class LoyaltyTest(unittest.TestCase):
    """Years in a seat and a danger shared (docs/systems/mod_systems/organizations.md, "Loyalty")."""

    def test_every_way_in_writes_the_year_down(self):
        for name in ("te_io_join", "te_io_bring"):
            body = block(EFFECTS, name)
            self.assertLess(body.index("add_to_variable_list = { name = te_io_m "), body.index("te_io_seat_since = {"), name)
        self.assertIn("te_io_seats_open = yes", block(EFFECTS, "te_io_activate"))
        self.assertIn("te_io_seats_check = yes", block(EFFECTS, "te_io_prune"))

    def test_the_seats_go_with_the_organization(self):
        for name in ("te_io_dissolve", "te_io_teardown"):
            body = block(EFFECTS, name)
            self.assertLess(body.index("te_io_list_empty = { L = te_io_se }"), body.rindex("destroy_container = yes"), name)

    def test_a_revolution_keeps_the_years(self):
        body = block(EFFECTS, "te_io_repair_after_civil_war")
        self.assertLess(body.index("te_io_join = yes"), body.index("te_io_seat_heir = yes"))

    def test_staying_out_costs_years_that_count(self):
        """A seat older than the years that count would lose none it feels."""
        body = block(EFFECTS, "te_io_seat_shaken")
        self.assertLess(body.index("subtract = te_io_years_full"), body.index("add = te_io_years_lost"))

    def test_the_danger_is_measured_in_an_event_of_its_own(self):
        """te_shared_threat_measure fills a temporary list, which lasts for the whole effect."""
        self.assertEqual(EFFECTS.count("te_shared_threat_measure = yes"), 1)
        self.assertEqual(EFFECTS.count("te_io_danger_measure = "), 1)
        self.assertIn("trigger_event = { id = te_io_events.13 }", block(EFFECTS, "te_io_org_month"))

    def test_a_suspended_duty_is_asked_and_told(self):
        """Whoever suspended its duty is called like the rest, no rule moves it, and staying out is free."""
        self.assertNotIn("te_io_unsworn", block(TRIGGERS, "te_io_callable"))
        self.assertRegex(block(EFFECTS, "te_io_refuse"), r"scope:te_io_c = {\s+if = {\s+limit = { te_io_unsworn = no }")
        self.assertRegex(block(VALUES, "te_io_duty_chance"), r"limit = { te_io_unsworn = yes }\s+value = 0")
        self.assertRegex(EVENTS, r"limit = { te_io_unsworn = yes }\s+custom_tooltip = te_io_refuse_unsworn_tt")
        self.assertIn("costs nothing", LOC["te_io_refuse_unsworn_tt"])
        self.assertIn("te_io_seat_suspended = yes", block(EFFECTS, "te_io_row"))
        self.assertIn("GetCustom('te_io_unsworn_t')", LOC["te_io_row_member_tt"])
        back = re.search(r"(?m)^te_io_duty_back = (\d+)", read("common/script_values/te_io_loyalty_values.txt"))[1]
        self.assertIn(f"#v {back}#!", LOC["te_io_unsworn_line"])
        self.assertFalse("te_io_duty_suspend = { BY" in EFFECTS + EVENTS + SGUIS + ON_ACTIONS)  # a start's alone

    def test_a_player_is_told_what_staying_out_takes(self):
        for name in ("much", "bound", "vote"):
            self.assertIn("Five of our years", LOC[f"te_io_refuse_{name}_tt"])
        self.assertRegex(VALUES, r"te_io_years_lost = 5\b")


class CountryListTest(unittest.TestCase):
    """A country's panel lists the organizations it sits in (the owner, 2026-12-28)."""

    def test_the_list_is_kept_with_its_seats(self):
        refresh = block(EFFECTS, "te_io_refresh")
        self.assertLess(refresh.index("clear_variable_list = te_io_in"),
                        refresh.index("add_to_variable_list = { name = te_io_in target = scope:te_io_o }"))

    def test_one_that_ends_is_off_every_list_first(self):
        gone = block(EFFECTS, "te_io_dissolve")
        self.assertLess(gone.index("remove_list_variable = { name = te_io_in"), gone.index("destroy_container = yes"))


class SeveralOfOnePurposeTest(unittest.TestCase):
    """A country may sit in several for one purpose, at a price (the owner, 2026-12-28)."""

    def test_two_seats_share_what_the_second_was_quoted(self):
        rates = [float(x) for x in re.findall(r"multiply = ([\d.]+)", block(VALUES, "te_io_crowding"))]
        self.assertEqual(rates, [0.25, 0.5])
        self.assertEqual(2 * (1 + rates[0]), 1 + (1 + rates[1]))

    def test_defense_alone_is_exclusive_by_default(self):
        late = " ".join(block(EFFECTS, "te_io_rules_late").split())
        self.assertIn("if = { limit = { te_io_does = { K = 1 } } te_io_rule_fill = { N = 10 D = 2 } } "
                      "else = { te_io_rule_fill = { N = 10 D = 1 } }", late)
        self.assertIn("te_io_rules_late = yes", block(EFFECTS, "te_io_prune"))

    def test_every_way_in_asks_and_no_way_out_does(self):
        for name in ("te_io_bring", "te_io_activate", "te_io_ask_in"):
            self.assertIn("te_io_unbound", block(EFFECTS, name), name)
        self.assertIn("te_io_unbound = no", block(TRIGGERS, "te_io_lapses"))
        self.assertEqual(SGUIS.count("te_io_unbound = yes"), 3)  # apply, accept an invitation, found
        # A start seats whom it likes, and a member that sits in both stays.
        for name in ("te_io_join", "te_io_prune", "te_io_org_month"):
            self.assertNotIn("te_io_unbound", block(EFFECTS, name), name)
        self.assertIn("NOT = { te_io_is_member = yes }", block(VALUES, "te_io_why_clash"))


class SubjectsTest(unittest.TestCase):
    """Rule 9: whether subjects may sit, and whether a member's come in with it (the owner, 2026-12-28)."""

    def test_every_way_in_asks_the_rule(self):
        for name in ("te_io_prune", "te_io_draft", "te_io_activate", "te_io_ask_in", "te_io_motion_close", "te_io_ai_move",
                     "te_io_show", "te_io_draft_choose", "te_io_bring"):
            self.assertIn("te_io_may_sit = yes", block(EFFECTS, name), name)
            self.assertNotIn("te_io_can_act", block(EFFECTS, name), name)

    def test_one_that_came_with_its_overlord_has_no_say_and_no_price(self):
        for name in ("te_io_ballot", "te_io_forecast", "te_io_weigh", "te_io_rule_set", "te_io_org_month"):
            self.assertIn("te_io_brought = no", block(EFFECTS, name), name)
        self.assertIn("te_io_brought = no", block(TRIGGERS, "te_io_may_move"))
        self.assertIn("NOT = { te_io_sits_under = { C = $C$ } }", block(TRIGGERS, "te_io_waits"))
        self.assertRegex(block(EFFECTS, "te_io_refresh"),
                         r"te_io_brought = no \}\s*change_variable = \{ name = te_io_v_inf add = te_io_price")

    def test_it_goes_when_its_overlord_does(self):
        empty = block(EFFECTS, "te_io_seat_empty")
        self.assertLess(empty.index("every_subject_or_below"), empty.index("te_io_m target = scope:te_io_c"))


class InvitationTest(unittest.TestCase):
    """A player is asked in by a notice and answers on the page, where the rules are (the owner, 2027-01-01)."""

    def test_the_founding_asks_by_notice_and_not_by_event(self):
        self.assertIn("te_io_invite = yes", block(EFFECTS, "te_io_activate"))
        self.assertNotIn("te_io_events.1 ", EVENTS)
        invite = block(EFFECTS, "te_io_invite")
        self.assertIn("MSG = te_io_msg_invited", invite)
        # The alert's variable and the list's entry lapse together.
        self.assertEqual(re.findall(r"days = (\d+)", invite), ["92", "92"])

    def test_the_alert_goes_out_with_the_last_invitation(self):
        alert = block(code("common/alert_types/te_system_alerts.txt"), "te_io_invitation")
        self.assertIn("has_variable = te_io_ivd", alert)
        self.assertIn("te_io_invites_due = yes", block(EFFECTS, "te_io_window"))
        self.assertIn("remove_variable = te_io_ivd", block(EFFECTS, "te_io_invites_due"))

    def test_an_invitation_ends_with_a_seat_and_with_the_organization(self):
        self.assertIn("te_io_invite_forget = yes", block(EFFECTS, "te_io_join"))
        dissolve = block(EFFECTS, "te_io_dissolve")
        self.assertLess(dissolve.index("te_io_invite_forget = yes"), dissolve.index("destroy_container = yes"))
        self.assertIn("te_io_list_forget = { L = te_io_iv }", block(EFFECTS, "te_io_teardown"))

    def test_accepting_asks_what_applying_asks_but_a_door(self):
        answer = block(block(SGUIS, "te_io_invited_sgui"), "is_valid")
        for need in ("te_io_btn_cause", "te_io_may_sit", "te_io_unbound", "te_io_btn_influence"):
            self.assertIn(f"{need} = yes", answer)
        self.assertIn("te_io_embargoed = no", answer)
        self.assertNotIn("te_io_need_door", answer)
        # Apply, which may put it to a vote, makes way for Accept.
        self.assertIn("te_io_invited = no", block(SGUIS, "te_io_act_sgui"))


class VotesTest(unittest.TestCase):
    """te_io_needed against the text: more for than against, or two for each one against."""

    def test_the_alert_opens_the_organization_it_is_about(self):
        """Vote Open is lit by te_io_wants_us, so its click picks by the same test, and before the window is drawn."""
        alert = block(EFFECTS, "te_io_votes_due")
        click = block(SGUIS, "te_io_open_vote_sgui")
        for body in (alert, click):
            self.assertIn("te_io_wants_us = { C = te_io_c }", body)
        self.assertIn("te_io_waits = { C = $C$ }", block(TRIGGERS, "te_io_wants_us"))
        self.assertLess(click.index("name = te_io_vo value = scope:te_io_pick"), click.index("te_io_window = yes"))

    def test_an_automatic_vote_waits_for_the_ballot_and_only_admits(self):
        """Cast beside the AI members' votes, while te_io_mo stands, so it can be overruled and asked for until then."""
        ballot = block(EFFECTS, "te_io_ballot")
        self.assertLess(ballot.index("te_io_auto_cast = yes"), ballot.index("remove_variable = te_io_mo"))
        self.assertEqual(EFFECTS.count("te_io_auto_cast = yes"), 1)
        on = block(TRIGGERS, "te_io_auto_on")
        for need in ("var:te_io_mt ?= 1", "has_variable = te_io_mo", "is_player = yes"):
            self.assertIn(need, on)
        for rank, k in (("great", 1), ("major", 2)):
            self.assertRegex(on, rf"var:te_io_ag \?= {k} \}}\s*\}}\s*country_rank < rank_value:{rank}_power")
        cast = block(EFFECTS, "te_io_auto_cast")
        self.assertRegex(cast, r"te_io_auto_for = \{ C = te_io_c \}[\s}]*te_io_vote = \{ L = te_io_vy N = te_io_y \}")
        self.assertRegex(cast, r"te_io_auto_against = \{ C = te_io_c \}[\s}]*te_io_vote = \{ L = te_io_vn N = te_io_x \}")

    def test_an_automatic_vote_is_for_or_against_never_both(self):
        self.assertIn("te_io_auto_foe = no", block(TRIGGERS, "te_io_auto_for"))
        self.assertIn("te_io_auto_foe = yes", block(TRIGGERS, "te_io_auto_against"))

    def test_every_choice_on_newcomers_has_its_button_and_outlives_a_revolution(self):
        ops = [int(n) for n in re.findall(r"te_io_auto_sgui'\)\]\"\s*\}\s*blockoverride \"view_click\" \{\s*onclick = [^\n]*CFixedPoint\)(\d+)'", GUI)]
        self.assertEqual(sorted(ops), [0, 1, 2, 10, 11, 12, 20, 21, 22, 23])
        press = block(SGUIS, "te_io_auto_sgui")
        self.assertIn("te_io_votes_due = yes", press)
        for k in range(3):
            self.assertRegex(press, rf"scope:op = {21 + k} \}}\s*add_to_variable_list = \{{ name = te_io_aa_{k} ")
            self.assertIn(f"te_io_heir = {{ L = te_io_aa_{k} }}", block(EFFECTS, "te_io_repair_after_civil_war"))

    @staticmethod
    def needed(motion, against):
        return max(against * 2 if motion in (2, 4, 5) else against + 1, 1)

    def test_the_value_is_the_rule(self):
        body = " ".join(block(VALUES, "te_io_needed").split())
        self.assertEqual(body, "value = var:te_io_x multiply = var:te_io_mx "
                               "if = { limit = { var:te_io_mx = 1 } add = 1 } min = 1")
        self.assertEqual([self.needed(1, 0), self.needed(1, 3), self.needed(2, 0), self.needed(4, 3)], [1, 4, 1, 6])

    def test_the_hovers_parts_are_the_whole_opinion(self):
        parts = re.findall(r"te_io_op_\w+", block(VALUES, "te_io_opinion"))
        row = block(EFFECTS, "te_io_row")
        self.assertEqual(sorted(parts), sorted(set(re.findall(r"te_io_op_\w+", row))))
        self.assertEqual(len(parts), 5)

    def test_ai_members_hold_their_votes_only_for_a_player(self):
        opened = block(EFFECTS, "te_io_motion_open")
        self.assertRegex(opened, r"any_in_list = \{ variable = te_io_m is_player = yes \}\s*\}\s*"
                                 r"set_variable = \{ name = te_io_mo value = 1 \}\s*te_io_ask_all = yes\s*te_io_auto_tell = yes\s*\}\s*else = \{\s*te_io_ballot = yes")
        # Nothing closes early while they wait, and they vote before the months run out.
        self.assertRegex(block(EFFECTS, "te_io_motion_check"), r"NOR = \{\s*has_variable = te_io_mo")
        self.assertRegex(block(EFFECTS, "te_io_motion_month"), r"has_variable = te_io_mo\s*var:te_io_ml <= 1")
        self.assertIn("remove_variable = te_io_mo", block(EFFECTS, "te_io_ballot"))
        self.assertIn("remove_variable = te_io_mo", block(EFFECTS, "te_io_motion_end"))

    def test_a_forecasts_verdict_is_the_rule_of_the_vote(self):
        """te_io_margin_worst and _best against te_io_needed, every split of ten members."""
        for name in ("te_io_margin_worst", "te_io_margin_best"):
            body = " ".join(block(VALUES, name).split())
            self.assertIn("multiply = var:te_io_mx if = { limit = { var:te_io_mx = 1 } add = 1 } "
                          "multiply = -1 add = var:te_io_fy", body)
        for motion in (1, 2, 3, 4, 5):
            for yes in range(1, 11):
                for no in range(0, 11 - yes):
                    margin = yes - (no * 2 if motion in (2, 4, 5) else no + 1)
                    self.assertEqual(margin >= 0, yes >= self.needed(motion, no), (motion, yes, no))

    def test_a_forecast_leaves_no_motion_behind(self):
        self.assertIn("te_io_motion_kind = { M = 0 }", block(EFFECTS, "te_io_row_forecast_fill"))

    def test_the_pages_forecast_comes_after_the_rows(self):
        """A row's forecast clears the organization's te_io_fy on its way out."""
        shown = block(EFFECTS, "te_io_show")
        self.assertGreater(shown.index("te_io_page_forecast = yes"), shown.rindex("te_io_rows_odds"))

    def test_the_record_goes_with_its_organization(self):
        for name in ("te_io_dissolve", "te_io_teardown"):
            self.assertIn("te_io_list_empty = { L = te_io_hl }", block(EFFECTS, name), name)

    def test_nobody_votes_on_their_own_expulsion(self):
        self.assertRegex(block(TRIGGERS, "te_io_waits"), r"var:te_io_mt = 4\s*var:te_io_mt = 5\s*\}\s*\}\s*NOT = \{ var:te_io_mw = scope:\$C\$ \}")


class ExpulsionTest(unittest.TestCase):
    """Moving to expel a member costs relations with it (the owner, 2027-01-01)."""

    def test_the_mover_pays_at_once_and_a_vote_of_the_rules_has_none(self):
        opened = block(EFFECTS, "te_io_motion_open")
        self.assertLess(opened.index("te_io_expel_moved = yes"), opened.index("te_io_motion_check = yes"))
        moved = block(EFFECTS, "te_io_expel_moved")
        self.assertRegex(moved, r"var:te_io_mt = 4\s*NOT = \{ scope:te_io_mover = \{ this = scope:te_io_subj \} \}")
        self.assertIn("MSG = te_io_msg_expel_moved", moved)
        self.assertIn("scope:te_io_subj = { save_scope_as = te_io_mover }", block(EFFECTS, "te_io_put_to_vote"))

    def test_the_mover_does_not_pay_twice(self):
        self.assertIn("te_io_moved_expulsion = no", block(EFFECTS, "te_io_remember_list"))
        self.assertIn("te_io_var_forget = { N = te_io_mb }", block(EFFECTS, "te_io_motion_end"))
        closed = block(EFFECTS, "te_io_motion_close")
        self.assertLess(closed.rindex("te_io_record = {"), closed.index("te_io_motion_end = yes"))

    def test_the_texts_figures_are_the_scripts(self):
        self.assertRegex(VALUES, r"(?m)^te_io_expel_move_relations = -25$")
        self.assertRegex(VALUES, r"(?m)^te_io_expel_vote_relations = -10$")
        for key in ("te_io_btn_expel_tt", "te_io_past_tt", "notification_te_io_msg_expel_moved_desc"):
            self.assertIn("#negative_value 25#!", LOC[key], key)
        for key in ("te_io_btn_expel_tt", "te_io_past_tt", "te_io_btn_for_expel_tt"):
            self.assertIn("#negative_value 10#!", LOC[key], key)

    def test_the_ai_weighs_it_and_does_not_ask_again_soon(self):
        weighed = block(EFFECTS, "te_io_ai_expel")
        for part in ("te_io_spared_lately = no", '"relations(scope:te_io_subj)" < $BELOW$', "te_io_margin_best >= 0"):
            self.assertIn(part, weighed)
        # No motion is left behind where it decides against one.
        self.assertIn("te_io_motion_kind = { M = 0 }", weighed.split("else = {")[1])
        self.assertIn("te_io_ai_expel = {", block(EFFECTS, "te_io_ai_move"))
        self.assertNotIn("te_io_motion = { M = 4 }", block(EFFECTS, "te_io_ai_move"))
        self.assertIn("set_variable = { name = te_io_ez value = year }", block(EFFECTS, "te_io_motion_close"))


class TiesTest(unittest.TestCase):
    """The rest of the mod knows who sits with whom, beside its blocs and treaties (the owner, 2026-12-25)."""

    def test_the_mods_own_questions_ask_organizations_too(self):
        for rel, name, call in (
                ("common/scripted_triggers/covert_warfare_triggers.txt", "covert_is_friend", "te_io_defends_with"),
                ("common/scripted_triggers/te_proxy_war_triggers.txt", "te_px_stands_with", "te_io_defends_with"),
                ("common/scripted_triggers/misc_triggers.txt", "te_treaty_parties_have_military_ties",
                 "te_io_defends_with"),
                ("common/scripted_triggers/formable_gating_triggers.txt", "is_aligned_with_root", "te_io_unites_with"),
                ("common/scripted_triggers/formable_gating_triggers.txt", "te_union_long_partner",
                 "te_io_unites_long_with"),
                ("common/scripted_triggers/formable_gating_triggers.txt", "te_union_ai_long_partners",
                 "te_io_union_ripe"),
                ("common/script_values/un_dossier_values.txt", "un_lean_proposer", "te_io_sits_with"),
                ("common/script_values/un_dossier_values.txt", "un_lean_target", "te_io_sits_with")):
            with self.subTest(name=name):
                self.assertIn(call, block(code(rel), name))

    def test_they_ask_only_a_variable_the_switch_leaves_unset(self):
        for name in ("te_io_defends_with", "te_io_sits_with", "te_io_unites_with", "te_io_unites_long_with", "te_io_union_ripe"):
            reads = re.findall(r"var:te_io_o_\w+ (\S+)", block(TRIGGERS, name))
            self.assertTrue(reads and set(reads) == {"?="}, name)

    def test_a_unification_play_attacks_nobody(self):
        unify = {name for name, _ in PLAYS} | {"dp_unify_russia"}  # the last a civil war between Russian factions
        found = dict(vanilla_plays(VANILLA_PLAYS))
        self.assertIn("dp_unify_arabia", found)  # annexes one country, for infamy: an attack
        unify |= {name for name, goal in found.items() if goal in ("unification", "unification_leadership")}
        self.assertEqual(sorted(re.findall(r"is_diplomatic_play_type = (\w+)", block(TRIGGERS, "te_io_play_unifies"))),
                         sorted(unify))

    def test_a_mandate_and_a_decree_attack_nobody(self):
        no_attack = block(TRIGGERS, "te_io_play_no_attack")
        for line in ("te_io_play_unifies = yes", "is_diplomatic_play_type = dp_te_un_mandate_restore_state",
                     "te_nz_is_decree_play = yes"):
            self.assertIn(line, no_attack)
        for name in ("te_io_play_opened", "te_io_war_opened"):
            self.assertIn("te_io_play_no_attack = no", block(ON_ACTIONS, name))

    def test_who_attacks_a_fellow_member_is_out_before_the_call(self):
        body = block(ON_ACTIONS, "te_io_play_opened")
        self.assertLess(body.index("te_io_attacked_fellow = yes"), body.index("te_io_call = yes"))


    def test_an_ally_by_treaty_is_asked_too(self):
        callable_ = block(TRIGGERS, "te_io_callable")
        self.assertNotRegex(callable_, r"has_treaty_\w+ = \{ TARGET = scope:te_io_target \}")
        self.assertEqual(len(re.findall(r"has_treaty_\w+ = \{ TARGET = scope:te_io_att \}", callable_)), 2)
        self.assertIn("NOT = { is_diplomatic_play_participant_with = scope:te_io_target }", callable_)

    def test_who_already_fights_either_side_is_not_called(self):
        """te_io_call_stands spares a player that; the AI must not lose prestige for it either."""
        for name in ("te_io_callable", "te_io_call_stands"):
            for who in ("te_io_target", "te_io_att"):
                self.assertIn(f"NOT = {{ has_war_with = scope:{who} }}", block(TRIGGERS, name), name)


class EmbargoTest(unittest.TestCase):
    """America and Cuba shared a trade organization across America's embargo (the 2026 start's first game)."""

    def test_the_pact_is_read_from_the_country_that_made_it(self):
        both = block(TRIGGERS, "te_io_embargo_on") + block(TRIGGERS, "te_io_embargoed")
        pacts = re.findall(r"has_diplomatic_pact = \{ (who = \S+) type = embargo( is_initiator = yes)? \}", both)
        self.assertEqual(pacts, [("who = scope:te_io_tc", " is_initiator = yes"), ("who = prev", " is_initiator = yes")])

    def test_every_way_in_asks(self):
        self.assertIn("te_io_embargoed = no", block(TRIGGERS, "te_io_seat_clear"))
        apply = block(block(SGUIS, "te_io_act_sgui"), "is_valid").split("limit = { scope:op = 3 }")[1].split("trigger_else")[0]
        self.assertIn("te_io_embargoed = no", apply)
        lapse = block(TRIGGERS, "te_io_lapses")
        self.assertIn("scope:te_io_c = { OR = { te_io_embargoed = yes te_io_unbound = no } }", " ".join(lapse.split()))

    def test_no_relations_outweigh_one(self):
        against = " ".join(block(VALUES, "te_io_why_embargo").split())
        self.assertIn("OR = { te_io_embargo_on = yes AND = { NOT = { te_io_is_member = yes } te_io_embargoed = yes } } } "
                      "add = -200", against)
        self.assertLess(100 * 0.5 + 20 + 40 - 200, number(VALUES, "te_io_join_at"))

    def test_a_member_weighs_it_by_who_laid_it(self):
        """Japan's embargo alone drove China out of the RCEP (the 2026 start's long game, 2027-01-01)."""
        against = " ".join(block(VALUES, "te_io_why_embargo").split())
        self.assertIn("limit = { te_io_is_member = yes scope:te_io_o = { NOT = { te_io_does = { K = 1 } } } te_io_embargo_on = yes } "
                      "add = te_io_embargo_weight } else_if", against)
        weight = " ".join(block(VALUES, "te_io_embargo_weight").split())
        self.assertIn("who = scope:te_io_c type = embargo is_initiator = yes } } add = gdp", weight)
        self.assertIn("min = 1 } multiply = te_io_embargo_most multiply = -1", weight)
        most = number(VALUES, "te_io_embargo_most")
        fits, market = 20, 25
        self.assertGreater(fits + market - 905 / 3807 * most, 0)  # Japan's part of the others' economy
        self.assertLess(fits + market - 0.9 * most, 0)  # most of the group

    def test_what_takes_no_notice_of_embargoes_shields_nobody(self):
        self.assertIn("te_io_heeds_embargoes = yes", block(TRIGGERS, "te_io_fellow"))


class JointEmbargoTest(unittest.TestCase):
    """Motions 7 and 8: the members embargo a country together, and lift it (the owner, 2026-12-28)."""

    def test_the_seat_pays_half_the_pact_by_rank(self):
        ranks = {name: value[1] for name, value in json.loads(read("vanilla_parsed/common/country_ranks.json")).items()}
        pact = float(json.loads(read("vanilla_parsed/common/diplomatic_actions.json"))["embargo"][1]["pact"][1]["cost"][1])
        body = block(VALUES, "te_io_joint_cover")
        covers = {"great_power": 100, "major_power": 75, "unrecognized_regional_power": 37, "unrecognized_power": 25}
        for rank, cover in covers.items():
            self.assertRegex(body, rf"rank_value:{rank} \}}\s*value = {cover}\b")
            mult = float(ranks[rank]["diplo_pact_cost"][1])
            self.assertEqual(int(pact * mult / 2), cover, rank)
        self.assertTrue(body.strip().startswith(f"value = {pact / 2:.0f}"))
        for name in ("te_io_refresh", "te_io_show"):
            self.assertIn("te_io_price_due", block(EFFECTS, name), name)

    def test_the_texts_figures_are_the_scripts(self):
        self.assertIn("te_io_joint_relations = -30", VALUES)
        self.assertIn("#negative_value 30#!", LOC["te_io_btn_embargo_tt"])
        self.assertIn("value = -10 }", block(EFFECTS, "te_io_joint_grudge"))
        for key in ("te_io_btn_embargo_tt", "te_io_page_joint_tt"):
            self.assertIn("#negative_value 10#! relations", LOC[key], key)

    def test_only_its_own_pacts_are_lifted(self):
        """A member's own embargo is neither listed, nor paid for, nor lifted."""
        start = block(EFFECTS, "te_io_joint_start")
        self.assertIn("NOT = { has_diplomatic_pact = { who = scope:te_io_c type = embargo is_initiator = yes } }",
                      start.split("save_scope_as = te_io_jx")[0])
        self.assertLess(start.index("te_io_joint_stands = yes"), start.index("create_diplomatic_pact"))
        self.assertLess(start.index("create_diplomatic_pact"), start.index("add_to_variable_list = { name = te_io_je"))
        self.assertEqual(EFFECTS.count("remove_diplomatic_pact"), 1)

    def test_every_way_out_lifts_it(self):
        for name in ("te_io_dissolve", "te_io_teardown", "te_io_motion_close", "te_io_joint_month"):
            self.assertIn("te_io_joint_end = yes", block(EFFECTS, name), name)
        self.assertIn("te_io_joint_leave = yes", block(EFFECTS, "te_io_seat_empty"))
        gone = block(EFFECTS, "te_io_teardown")
        self.assertLess(gone.index("te_io_joint_end"), gone.index("destroy_container"))

    def test_a_majority_can_always_lift_one(self):
        self.assertEqual(block(VALUES, "te_io_mul_for").count("te_io_undoes = no"), 2)
        self.assertIn("var:te_io_mt = 8", block(TRIGGERS, "te_io_undoes"))

    def test_the_members_tire_of_it(self):
        base = " ".join(block(VALUES, "te_io_op_base").split())
        self.assertIn("te_io_mt = 8 } add = { value = scope:te_io_o.te_io_joint_age multiply = 0.5 subtract = 10 max = 60 }", base)
        self.assertLess(base.index("te_io_mt = 8"), base.index("te_io_mt >= 3"))
        # With relations as low as an embargo takes them, a rival still comes round in the end, after ten years.
        self.assertGreaterEqual(60 - 0.3 * 50 - 30, number(VALUES, "te_io_lean_at"))


class PutOutTest(unittest.TestCase):
    """An open door stays shut for ten years to whom it put out (the owner, 2027-01-02)."""

    def test_an_open_door_asks_whether_it_was_put_out(self):
        walks = " ".join(block(TRIGGERS, "te_io_walks_in").split())
        self.assertIn("scope:te_io_o.var:te_io_u_1 = 1 scope:te_io_subj = { te_io_fits = yes te_io_put_out = no }", walks)
        self.assertEqual(walks.count("te_io_put_out"), 1)  # the founder's own guest comes in all the same

    def test_every_seat_taken_away_is_marked_and_none_given_up(self):
        self.assertIn("te_io_put_out_mark = yes", block(EFFECTS, "te_io_part"))
        for name in ("te_io_leave", "te_io_seat_empty"):
            self.assertNotIn("te_io_put_out_mark", block(EFFECTS, name))
        self.assertIn("te_io_part = yes", block(EFFECTS, "te_io_motion_close"))
        self.assertIn("te_io_part = yes", block(EFFECTS, "te_io_attacked_fellow"))
        self.assertIn("te_io_part = yes", block(EFFECTS, "te_io_turned_month"))

    def test_the_mark_lasts_ten_years_and_a_seat_ends_it(self):
        mark = block(EFFECTS, "te_io_put_out_mark")
        self.assertIn("name = te_io_po target = scope:te_io_c days = 3650", mark)
        self.assertLess(mark.index("te_io_put_out_forget"), mark.index("days = 3650"))
        self.assertIn("te_io_put_out_forget = yes", block(EFFECTS, "te_io_join"))

    def test_a_revolutions_winner_is_kept_out_too(self):
        # Not te_io_heir: that adds the winner with no end date.
        body = block(EFFECTS, "te_io_repair_after_civil_war")
        self.assertIn("te_io_put_out_mark = yes", body)
        self.assertNotIn("L = te_io_po", body)


class PromisedVotesTest(unittest.TestCase):
    """Support for Entry and Ask for a Vote (the owner, 2026-12-28)."""
    ARTICLE = code("common/treaty_articles/130_support_for_entry.txt")
    ACTIONS = code("common/diplomatic_actions/te_io_ask_vote.txt")

    def test_a_promise_is_cast_before_anyone_is_asked(self):
        opened = block(EFFECTS, "te_io_motion_open")
        self.assertLess(opened.index("te_io_pledges_cast = yes"), opened.index("te_io_ballot = yes"))
        self.assertLess(opened.index("te_io_pledges_cast = yes"), opened.index("te_io_motion_check = yes"))
        month = block(EFFECTS, "te_io_motion_month")
        self.assertLess(month.index("te_io_pledges_cast = yes"), month.index("te_io_ballot = yes"))
        self.assertNotIn("is_player", block(EFFECTS, "te_io_pledges_cast"))
        self.assertIn("te_io_pledged = { C = te_io_subj }", block(EFFECTS, "te_io_forecast"))

    def test_the_mark_is_set_by_the_article_and_asked_first(self):
        self.assertIn("set_variable = { name = te_io_pg value = 1 }", block(self.ARTICLE, "on_entry_into_force"))
        self.assertTrue(block(TRIGGERS, "te_io_pledged").split()[2] == "te_io_pg")

    def test_a_founders_promise_opens_its_door(self):
        self.assertIn("te_io_founder_pledged = { C = te_io_subj }", block(TRIGGERS, "te_io_walks_in"))
        self.assertIn("te_io_founder_pledged = { C = te_io_c }", block(SGUIS, "te_io_act_sgui"))

    def test_the_window_and_the_action_strike_the_same_deal(self):
        window = block(block(SGUIS, "te_io_ask_sgui"), "effect")
        for side, call in (("for", "{ L = te_io_vy N = te_io_y }"), ("against", "{ L = te_io_vn N = te_io_x }")):
            action = block(self.ACTIONS, f"te_io_ask_vote_{side}_action")
            self.assertIn("te_io_ask_struck = " + call, block(action, "accept_effect"))
            self.assertIn("te_io_ask_struck = " + call, window)
            self.assertIn(f"te_io_ask_vote_{side}_action", SGUIS)

    def test_nothing_is_owed_for_a_vote_that_is_over(self):
        struck = block(EFFECTS, "te_io_ask_struck")
        self.assertLess(struck.index("te_io_ask_open = { C = target_country }"), struck.index("set_owes_obligation_to"))
        self.assertIn("clear_variable_list = te_io_kd", block(EFFECTS, "te_io_votes_clear"))
        self.assertIn("te_io_ask_over = yes", block(EFFECTS, "te_io_motion_end"))


class RelationsTest(unittest.TestCase):
    """X.relations:this compares X with itself and reads 0 (read in game, 2026-12-25): no country's view of another
    counted, nobody wanted a consultation, and every ally stayed out of a war."""

    def test_relations_are_read_between_two_countries(self):
        for path in sorted((ROOT / "common").glob("*/te_io*.txt")) + [ROOT / "events/te_io_events.txt"]:
            text = re.sub(r"#[^\n]*", "", path.read_text(encoding="utf-8-sig"))
            self.assertNotRegex(text, r"relations:(this|prev|scope)", path.name)
            self.assertNotRegex(text, r'(?<!")\brelations\(', path.name)
        for name in ("te_io_st_rel", "te_io_op_rel", "te_io_call_chance"):
            self.assertIn('"relations(scope:te_io_', block(code("common/script_values/te_io_values.txt"), name), name)

    @staticmethod
    def stance(relations, need, fits=True):
        return relations * 0.5 + (20 if fits else -40) + need

    def test_what_relations_now_decide(self):
        """The figures the design rests on, with relations counted."""
        values = code("common/script_values/te_io_values.txt")
        self.assertRegex(block(values, "te_io_st_rel"), r"multiply = 0\.5\s*round = yes")
        self.assertEqual(re.findall(r"value = (-?\d+)", block(values, "te_io_st_fit")), ["-40", "20"])
        self.assertRegex(values, r"(?m)^te_io_join_at = 30$")
        self.assertRegex(block(values, "te_io_why_council"), r"te_io_does = \{ K = 3 \} \} \}\s*add = 5\b")
        # Consultation takes a little goodwill; defense takes good relations or a rival in common.
        self.assertGreaterEqual(self.stance(10, 5), 30)
        self.assertLess(self.stance(0, 5), 30)
        self.assertGreaterEqual(self.stance(20, 0), 30)
        self.assertGreaterEqual(self.stance(-20, 20), 30)
        # A member stays until the others are hostile to it, and an outsider to the circle needs more than friendship.
        self.assertGreaterEqual(self.stance(-40, 0), 0)
        self.assertLess(self.stance(-60, 5), 0)
        self.assertLess(self.stance(100, 5, fits=False), 30)

    def test_a_friend_answers_more_readily_than_a_stranger(self):
        chance = block(code("common/script_values/te_io_values.txt"), "te_io_call_chance")
        self.assertRegex(chance, r'add = \{\s*value = "relations\(scope:te_io_target\)"\s*multiply = 0\.4')
        self.assertRegex(chance, r'subtract = \{\s*value = "relations\(scope:te_io_att\)"\s*multiply = 0\.4')


class SeatsTest(unittest.TestCase):
    def test_who_may_join_is_the_uns_test_without_recognition(self):
        un = block(code("common/scripted_triggers/un_membership_triggers.txt"), "un_membership_eligible")
        ours = block(TRIGGERS, "te_io_can_act")
        self.assertEqual(ours.split()[:-6], un.replace("NOT = { un_government_unrecognized = yes }", "").split())

    def test_a_rival_of_its_own_alone_is_shared_with_nobody(self):
        values = code("common/script_values/te_io_values.txt")
        self.assertIn("te_io_threat_to_others = yes", block(values, "te_io_why_shared"))
        self.assertIn("NOT = { this = scope:te_io_c }", block(TRIGGERS, "te_io_threat_to_others"))

    def test_one_seats_influence_does_not_buy_two(self):
        """The figure lags the seat by a day, so on a paused game it would pay for each seat in turn."""
        self.assertIn("NOT = { has_variable = te_io_jn }", block(TRIGGERS, "te_io_btn_influence"))
        self.assertIn("te_io_btn_influence = yes", block(block(SGUIS, "te_io_invited_sgui"), "is_valid"))

    def test_a_free_seat_makes_a_player_wait_for_nothing(self):
        mark = block(code("common/scripted_effects/te_io_effects.txt"), "te_io_seat_mark")
        self.assertRegex(mark, r"limit = \{ scope:te_io_o = \{ te_io_seat_free = no \} \}\s*"
                               r"set_variable = \{ name = te_io_jn value = 1 days = 3 \}")


class FoundingTest(unittest.TestCase):
    def test_an_ai_drafts_only_what_it_may_found(self):
        """Six of sixteen failures in the game of 2026-12-25 had the willing and the influence: five founders already
        sat in one for the purpose, and the Soviet Union, a bloc's leader, was gathering the unaligned."""
        found = block(code("common/scripted_effects/te_io_effects.txt"), "te_io_ai_found")
        self.assertLess(found.index("te_io_pick_open = yes"), found.index("te_io_draft = yes"))
        pick = block(code("common/scripted_triggers/te_io_triggers.txt"), "te_io_pick_open")
        self.assertIn("te_io_free_for = { K = 3 }", pick)
        self.assertIn("is_target_in_variable_list = { name = te_io_m target = scope:te_io_tf }",
                      block(code("common/scripted_triggers/te_io_triggers.txt"), "te_io_free_for"))
        self.assertRegex(pick, r"limit = \{ var:te_io_pb = 4 \}\s*is_in_power_bloc = no")

    def test_founding_costs_what_the_page_says(self):
        """500 influence, as a power bloc, with defense, trade or consultation; 250 for the rest (owner, 2027-01-01)."""
        cost = block(VALUES, "te_io_found_cost")
        ai = block(TRIGGERS, "te_io_ai_can_found")
        for name, figure in (("te_io_founding", 500), ("te_io_founding_small", 250)):
            self.assertRegex(block(MODIFIERS, name), rf"country_influence_cost_add = {figure}\b")
            self.assertRegex(cost, rf"value = {figure}\b")
            self.assertRegex(ai, rf"influence >= {figure}\b")
            self.assertIn(f"#negative_value {figure}#!", LOC["te_io_draft_cost_tt"])
            self.assertIn(f"{name}_desc", LOC)
            self.assertIn(f"remove_modifier = {name}\n", block(EFFECTS, "te_io_teardown"))
        dear = re.findall(r"K = (\d+)", block(TRIGGERS, "te_io_founds_dear"))
        self.assertEqual(dear, ["1", "2", "3"])
        self.assertEqual(re.findall(r"var:te_io_pk = (\d+)", ai), dear)

    def test_the_page_names_every_part_of_the_seats_price(self):
        """Jake, 2027-01-02: 220 looked arbitrary. A part added to te_io_price needs its line."""
        price, show = block(VALUES, "te_io_price"), block(EFFECTS, "te_io_price_show")
        parts = re.findall(r"te_io_price_\w+", price)
        self.assertEqual(parts, [f"te_io_price_{p}" for p in ("1", "2", "3", "9", "subjects", "rank")])
        self.assertIn("te_io_crowding", block(VALUES, "te_io_price_others"))
        for part in (*parts, "te_io_price_others"):
            var = re.search(rf"name = te_io_pp_(\w) value = scope:te_io_pl\.{part} ", show).group(1)
            self.assertIn(f"GetCustom('te_io_price_{var}_t')", LOC["te_io_draft_cost_seat_tt"])
            for key in re.findall(r"te_io_price_line_\w+", block(CUSTOM, f"te_io_price_{var}_t")):
                self.assertIn(key, LOC)
        self.assertIn("'te_io_draft_cost_seat_tt'", GUI)

    def test_only_a_founding_in_play_is_charged(self):
        """A start's organizations open through te_io_activate, which charges nobody."""
        self.assertNotIn("te_io_found_charge", block(EFFECTS, "te_io_activate"))
        for text, name in ((SGUIS, "te_io_found_sgui"), (EFFECTS, "te_io_ai_found")):
            self.assertRegex(block(text, name), r"te_io_activate = yes\s+te_io_found_charge = yes", name)
        self.assertIn("te_io_btn_found = yes", block(SGUIS, "te_io_found_sgui"))
        self.assertIn("te_io_can_found = yes", block(EFFECTS, "te_io_ai_found"))
        self.assertRegex(block(EFFECTS, "te_io_found_charge"), r"name = te_io_jn value = 1 days = 3")

    def test_who_is_left_out_is_listed_and_not_weighed(self):
        text = code("common/scripted_effects/te_io_effects.txt")
        self.assertIn("add_to_variable_list = { name = te_io_wx target = scope:te_io_c }", block(text, "te_io_draft"))
        self.assertIn("variable = te_io_wx", block(text, "te_io_draft_choose"))
        self.assertIn("name = te_io_wx target", block(TRIGGERS, "te_io_draft_unwilling"))
        for name in ("te_io_st_rel", "te_io_least"):
            self.assertNotIn("te_io_wx", block(VALUES, name))
        for name in ("te_io_found_sgui", "te_io_pick_sgui"):
            self.assertIn("clear_variable_list = te_io_dx", block(SGUIS, name), name)

    def test_invite_all_and_none(self):
        """Jake, 2027-01-02. None writes down every country: were it the willing alone, those put off by them would say yes instead."""
        self.assertEqual(set(re.findall(r"AddScope\( 'te_io_all', MakeScopeValue\( '\(CFixedPoint\)(\d)'", GUI)), {"1", "2"})
        press = " ".join(block(SGUIS, "te_io_invite_all_sgui").split("effect =")[1].split())
        self.assertRegex(press, r"clear_variable_list = te_io_dx .*limit = \{ scope:te_io_all = 2 \} every_country = \{ limit = \{ is_player = no \} .*te_io_draft_show = yes")

    def test_nobody_sits_down_where_it_would_want_out(self):
        """Others may have joined the draft since it was asked, and an AI member leaves below 0."""
        text = code("common/scripted_effects/te_io_effects.txt")
        self.assertRegex(block(text, "te_io_activate"), r"te_io_stance >= 0\s*\}\s*te_io_join = yes")
        self.assertRegex(block(text, "te_io_org_month"), r"te_io_stance < 0")

    def test_a_seat_is_unpaid_only_after_three_months_below_zero(self):
        """Germany left NATO in a 2026 game, most likely over one month's shortage."""
        flat = {n: " ".join(t.split()) for n, t in {
            "long": block(TRIGGERS, "te_io_dry_long"), "why": block(VALUES, "te_io_why_influence"),
            "count": block(EFFECTS, "te_io_dry_count"), "month": block(EFFECTS, "te_io_month"),
            "org": block(EFFECTS, "te_io_org_month")}.items()}
        self.assertEqual(flat["long"], "influence < 0 has_variable = te_io_dry var:te_io_dry >= 3")
        self.assertIn("te_io_is_member = yes te_io_dry_long = yes } add = -100", flat["why"])
        self.assertNotIn("influence < 0", flat["why"])
        self.assertIn("te_io_held = no te_io_dry_long = yes } save_scope_as = te_io_c", flat["org"])
        self.assertNotIn("influence < 0", flat["org"])
        # Once a month, before any organization looks; a month at 0 or above, or without a seat, starts it over.
        self.assertEqual(EFFECTS.count("te_io_dry_count = yes"), 1)
        self.assertLess(flat["month"].index("te_io_dry_count = yes"), flat["month"].index("te_io_org_month = yes"))
        self.assertTrue(flat["count"].endswith("else = { te_io_var_forget = { N = te_io_dry } }"))
        self.assertIn("te_io_var_forget = { N = te_io_dry }", block(EFFECTS, "te_io_teardown"))

    def test_who_leaves_is_logged_with_its_influence_and_stance(self):
        month = block(code("common/scripted_effects/te_io_effects.txt"), "te_io_org_month")
        lines = re.findall(r'debug_log = "(TE_ORGANIZATIONS left\w* [^"]*)"', month)
        self.assertEqual(len(lines), 2)
        for line in lines:
            self.assertIn("influence=[THIS.Var('te_io_li').GetValue|0] stance=[THIS.Var('te_io_lt').GetValue|0]", line)
        self.assertLess(month.index("name = te_io_lt"), month.index("TE_ORGANIZATIONS left"))


class KnownNamesTest(unittest.TestCase):
    """A real organization's name goes to a group like it (a 1946 game had Poland found the European Economic Community)."""

    def test_each_is_checked_once_the_willing_are_known(self):
        draft = block(EFFECTS, "te_io_draft")
        self.assertGreater(draft.index("te_io_name_check = yes"), draft.index("name = te_io_wn add = 1"))
        earned = block(TRIGGERS, "te_io_name_earned")
        codes = re.findall(r"var:te_io_nm = (\d+)", earned)
        self.assertEqual([LOC[f"te_io_nm_{c}"] for c in codes],
                         ["European Defense Community", "European Economic Community", "Pan-American Union",
                          "Pan-African Congress", "Arab League", "Non-Aligned Movement", "International Standards Union"])
        self.assertIn("var:te_io_n >= 5", earned)


class LeastLikedMemberTest(unittest.TestCase):
    """A country joins a common defense only if it would defend the member it likes least (the owner, 2026-12-29: two
    defense organizations of 55 and 53 members)."""

    def test_the_worst_relations_decide_for_defense_alone(self):
        worst = " ".join(block(VALUES, "te_io_least").split())
        self.assertTrue(worst.count('max = "relations(scope:te_io_c)"') == 2, worst)
        why = " ".join(block(VALUES, "te_io_why_worst").split())
        self.assertIn("limit = { scope:te_io_o = { te_io_does = { K = 1 } } } add = te_io_least subtract = te_io_worst_at", why)
        self.assertIn("limit = { te_io_is_member = yes } multiply = 0.5", why)

    def test_a_draft_fills_one_at_a_time(self):
        draft = " ".join(block(EFFECTS, "te_io_draft").split())
        self.assertIn('order_by = "relations(scope:te_io_fo)" min = 0 max = 500', draft)
        self.assertNotIn("every_country", draft)
        for name in ("te_io_st_rel", "te_io_least"):
            self.assertIn("variable = te_io_w ", " ".join(block(VALUES, name).split()))


class StartDateOrganizationsTest(unittest.TestCase):
    """What a companion mod may set on an organization its start date has (te_io_l, te_io_sp, te_io_hy). Nothing here sets
    one, and every reader tests first, so one founded in play is as it was."""
    SET_BY_A_START = ("te_io_l", "te_io_sp", "te_io_hy", "te_io_rd")

    def test_nothing_in_this_mod_sets_them(self):
        everything = EFFECTS + EVENTS + SGUIS + ON_ACTIONS
        for name in self.SET_BY_A_START:
            self.assertNotRegex(everything, rf"set_variable = \{{ name = {name} ", name)
        self.assertNotRegex(everything, r"add_to_variable_list = \{ name = te_io_l ")
        self.assertNotRegex(everything, r"te_io_pb value = 6")

    def test_the_founding_members_are_written_only_with_a_date(self):
        body = " ".join(block(EFFECTS, "te_io_activate").split())
        self.assertIn("if = { limit = { has_variable = te_io_hy } every_in_list = { variable = te_io_m save_scope_as = te_io_c "
                      "scope:te_io_o = { add_to_variable_list = { name = te_io_fm target = scope:te_io_c } } } }", body)
        self.assertLess(body.index("clear_variable_list = te_io_w"), body.index("te_io_fm"))

    def test_who_is_held_neither_leaves_nor_is_moved_against(self):
        month = block(EFFECTS, "te_io_org_month")
        self.assertEqual(month.count("te_io_held = no"), 3)  # both picks, and whoever an empty pick left in te_io_c
        self.assertRegex(month, r"te_io_held = no\s+te_io_stance < 0")
        move = block(EFFECTS, "te_io_ai_move")
        self.assertRegex(move, r"te_io_held = no\s+te_io_st_rel <= -15\s*\}[^{]*any_in_list[^\n]*\s*\}\s*te_io_ai_expel = \{ BELOW = 0 \}")
        self.assertNotIn("te_io_held", SGUIS)  # a player may leave, and may move to expel

    def test_its_other_seats_do_not_count_against_one_it_is_held_to(self):
        first = block(VALUES, "te_io_why_other").split("add = -40")[0]
        self.assertIn("te_io_held = no", first)

    def test_a_price_of_its_own_is_the_same_for_all(self):
        price = " ".join(block(VALUES, "te_io_price").split())
        self.assertTrue(price.endswith("multiply = te_io_price_rank multiply = te_io_crowding round = yes if = { limit = { scope:te_io_o = { has_variable = te_io_sp } } "
                                       "value = scope:te_io_o.var:te_io_sp }"), price)

    def test_readiness_comes_before_the_limits(self):
        chance = " ".join(block(VALUES, "te_io_call_chance").split())
        self.assertTrue(chance.endswith("if = { limit = { scope:te_io_o = { has_variable = te_io_rd } } "
                                        "add = scope:te_io_o.var:te_io_rd } min = 2 max = 95"), chance)

    def test_a_named_list_is_whom_it_is_for(self):
        fits = " ".join(block(TRIGGERS, "te_io_fits").split())
        self.assertIn("limit = { scope:te_io_o.var:te_io_b = 6 }", fits)
        self.assertIn("has_variable_list = te_io_l is_target_in_variable_list = { name = te_io_l ", fits)
        self.assertIn(6, {int(x) for x in re.findall(r"var:te_io_b = (\d)", block(CUSTOM, "te_io_for_t"))})

    def test_a_member_is_not_asked_to_join_nor_told_at_the_start(self):
        body = " ".join(block(EFFECTS, "te_io_activate").split())
        self.assertIn("limit = { is_player = yes te_past_start_date = yes te_io_outsider = yes "
                      "scope:te_io_o = { NOT = { has_variable = te_io_lg_old } } }", body)

    def test_a_revolutions_winner_takes_both_places(self):
        body = block(EFFECTS, "te_io_repair_after_civil_war")
        for name in ("te_io_fm", "te_io_l"):
            self.assertIn(f"te_io_heir = {{ L = {name} }}", body)
        for name in ("te_io_f", "te_io_ch", "te_io_sah", "te_io_rca", "te_io_rch"):
            self.assertIn(f"set_variable = {{ name = {name} value = scope:te_io_c }}", body)

    def test_who_leaves_is_no_founding_member_when_it_returns(self):
        self.assertIn("remove_list_variable = { name = te_io_fm target = scope:te_io_c }", block(EFFECTS, "te_io_seat_empty"))
        for name in ("te_io_part", "te_io_leave"):
            self.assertIn("te_io_seat_empty = yes", block(EFFECTS, name))


class EventsTest(unittest.TestCase):
    def test_a_players_answer_is_the_players(self):
        """Each option that acts names root as the country in hand: the effect that sent it may have gone on."""
        for effect in ("te_io_answer = yes", "te_io_refuse = yes"):
            at = EVENTS.index(effect)
            self.assertIn("root = { save_scope_as = te_io_c }", EVENTS[EVENTS.rindex("option = {", 0, at):at])


class ChairTest(unittest.TestCase):
    """The rotating and the elected chair, rule 8's third and fourth choices."""

    def test_the_terms_are_the_texts(self):
        self.assertEqual(re.findall(r"te_io_cm value = (\d+)", block(EFFECTS, "te_io_chair_pass")), ["12", "36", "2"])
        self.assertIn("for a year each", LOC["te_io_u_8_3_tt"])
        self.assertIn("for three years", LOC["te_io_u_8_4_tt"])
        self.assertIn("max = 3", block(EFFECTS, "te_io_chair_call"))
        self.assertIn("three members with the most", LOC["te_io_u_8_4_tt"])
        self.assertIn(">= 20", block(TRIGGERS, "te_io_lends_to"))
        self.assertIn("are 20 or better", LOC["te_io_chair_rules"])
        self.assertIn("are 20 or better", LOC["te_io_need_proposer"])

    def test_a_new_rule_and_a_new_organization_seat_a_chair(self):
        self.assertIn("te_io_chair_settle = yes", block(EFFECTS, "te_io_activate"))
        closed = block(EFFECTS, "te_io_motion_close")
        self.assertLess(closed.index("te_io_rule_put = { P = u }"), closed.index("te_io_chair_settle = yes"))
        self.assertIn("te_io_chair_forget = yes", block(EFFECTS, "te_io_chair_month"))

    def test_the_obligation_comes_before_the_motion(self):
        """A motion may close at once, and one that asks nobody costs nothing."""
        for name, moves in (("te_io_act_sgui", "te_io_motion = { M = 8 }"), ("te_io_row_sgui", "te_io_ask_in = yes"),
                            ("te_io_standard_sgui", "te_io_standard_move = yes"), ("te_io_rule_sgui", "te_io_rule_move = yes"),
                            ("te_io_sa_sgui", "te_io_sa_move_mission = yes"), ("te_io_jp_sgui", "te_io_jp_move_host = yes"),
                            ("te_io_rc_sgui", "te_io_rc_move = yes")):
            body = block(SGUIS, name)
            self.assertLess(body.index("te_io_chair_debt = yes"), body.rindex(moves), name)
        self.assertRegex(block(EFFECTS, "te_io_chair_debt"), r"te_io_may_move = no\s+te_io_chair_lends = yes")

    def test_an_election_leaves_nothing_behind(self):
        forget = block(EFFECTS, "te_io_chair_ballots_forget")
        for name in ("te_io_cl", *(f"te_io_c{x}_{n}" for x in "bv" for n in (1, 2, 3))):
            self.assertIn(f"= {name} }}", forget)
        count = block(EFFECTS, "te_io_chair_count")
        self.assertIn("remove_variable = te_io_cw", count)
        self.assertIn("te_io_chair_ballots_forget = yes", count)

    def test_an_ai_of_another_organization_never_moves(self):
        """A mover found for one organization stayed in hand for the next, where nobody could be found."""
        for name in ("te_io_ai_move", "te_io_ai_standard"):
            self.assertRegex(block(EFFECTS, name), r"scope:te_io_mover = \{\s*is_player = no\s*te_io_may_move = yes")


class VetoTest(unittest.TestCase):
    def test_it_is_settled_before_the_votes_are_read(self):
        closed = block(EFFECTS, "te_io_motion_close")
        self.assertLess(closed.index("te_io_veto_settle = yes"), closed.index("te_io_carried"))
        self.assertIn("NOT = { has_variable = te_io_vt }", block(TRIGGERS, "te_io_carried"))
        self.assertIn("N = te_io_vt", block(EFFECTS, "te_io_votes_clear"))

    def test_a_motion_that_lapses_costs_no_veto(self):
        """And the veto's AI voters are saved as te_io_c, so whom the motion is about is saved again after it."""
        closed = " ".join(block(EFFECTS, "te_io_motion_close").split())
        self.assertRegex(closed, r"limit = \{ te_io_lapses = no \} te_io_veto_settle = yes \} .{0,80}var:te_io_mw = \{ save_scope_as = te_io_c \}")
        self.assertIn("te_io_is_league = yes scope:te_io_c = { te_io_lg_target = no }", " ".join(block(TRIGGERS, "te_io_lapses").split()))

    def test_only_a_motion_that_would_carry_costs_relations(self):
        settle = block(EFFECTS, "te_io_veto_settle")
        self.assertIn("te_io_majority = yes", settle.split("every_in_list")[0])
        self.assertIn("value = -10", block(EFFECTS, "te_io_veto_price"))
        for key in ("te_io_u_2_4_tt", "te_io_btn_veto_tt"):
            self.assertIn("#negative_value 10#! relations", LOC[key])

    def test_no_veto_on_admission_or_on_lifting(self):
        holds = block(TRIGGERS, "te_io_veto_holds")
        self.assertIn("var:te_io_mt > 1", holds)
        self.assertIn("te_io_undoes = no", holds)

    def test_the_church_keeps_its_charter(self):
        """No dues, no chair and no veto, and the founding page can't found it, so the sets never reach it."""
        made = {int(n): int(v) for n, v in re.findall(r"te_io_u_(\d+) value = (\d)", block(code("common/scripted_effects/te_io_church_effects.txt"), "te_io_ch_make"))}
        self.assertEqual(set(made), set(RULES))
        self.assertEqual((made[2], made[8], made[15], made[16]), (1, 1, 1, 1))
        self.assertIn("te_io_is_church = no", block(EFFECTS, "te_io_dues_show"))
        for name in ("te_io_dues_month", "te_io_chair_month"):
            self.assertNotIn(name, block(code("common/scripted_effects/te_io_church_effects.txt"), "te_io_ch_month"))

    def test_two_for_each_against_as_before(self):
        self.assertRegex(block(VALUES, "te_io_mul_for"), r"var:te_io_u_2 = 2\s*var:te_io_u_2 = 4\s*\}\s*\}\s*value = 2")


class DuesTest(unittest.TestCase):
    """Money moves between budgets and is neither made nor lost, but for what buys strength."""

    @staticmethod
    def month(members, use, rate, fund=0.0):
        """te_io_dues_reckon and te_io_dues_collect in numbers. members: (gdp, people, in default) and, for an
        unrecognized one, True."""
        known = [not any(m[3:]) for m in members]
        members = [m[:3] for m in members]
        mean = sum(g for g, _, _ in members) / sum(p for _, p, _ in members)
        dues = sum(g / 1200 * rate for g, _, d in members if not d)
        lags = [max(p * mean - g, 0) for g, p, _ in members]
        every, theirs = sum(lags), sum(lag for lag, k in zip(lags, known) if k)
        rest = 1 + (theirs - every) / max(every, 1e-9) * 0.1
        part = [lag / max(theirs, 1e-9) * rest if k else lag / max(every, 1e-9) * 0.1 for lag, k in zip(lags, known)]
        aid = [min(p * dues, g / 600) for p, (g, _, _) in zip(part, members)]
        asked = {1: sum(aid) / dues, 2: (dues * 60 - fund) / dues, 3: 1}[use]
        asked = min(max(asked, 0), 1)
        return dues * asked, aid, asked

    def test_what_is_paid_is_what_is_got(self):
        for members in ([(5e8, 2e7, False), (1e7, 3e7, False), (9e7, 1e7, True)], [(1e9, 1e6, False), (1e6, 5e5, False)],
                        [(1e8, 1e7, False), (2e8, 2e7, False)],
                        [(5e8, 2e7, False), (1e8, 3e8, False, True), (9e6, 3e6, False)],
                        [(5e8, 2e7, False), (1e8, 3e8, False, True)]):
            for rate in (0.1, 0.25):
                paid, aid, _ = self.month(members, 1, rate)
                self.assertAlmostEqual(paid, sum(aid), places=2)
        self.assertEqual(self.month([(1e8, 1e7, False)], 2, 0.1, fund=1e8 / 1200 * 0.1 * 60)[0], 0)

    def test_an_unrecognized_member_gets_a_tenth_of_its_share(self):
        rich, poor, vast = (3e9, 2e7, False), (5e8, 2e7, False), (1e9, 1e8, False)
        _, before, _ = self.month([rich, poor, vast], 1, 0.1)
        paid, after, _ = self.month([rich, poor, vast + (True,)], 1, 0.1)
        self.assertAlmostEqual(after[2], before[2] / 10, places=4)
        self.assertGreater(after[1], before[1])
        self.assertAlmostEqual(paid, sum(after), places=2)
        # With no recognized member to take the rest, everyone pays less.
        self.assertLess(self.month([rich, vast + (True,)], 1, 0.1)[2], 0.11)
        self.assertRegex(VALUES, r"te_io_unrec_part = 0\.1\b")
        self.assertIn("a tenth", LOC["te_io_u_16_1_tt"])
        for name in ("te_io_aid_now", "te_io_dues_good_1"):
            self.assertIn("limit = { is_country_type = unrecognized }", " ".join(block(VALUES, name).split()))

    def test_the_script_is_that_sum(self):
        one = lambda name: " ".join(block(VALUES, name).split())
        self.assertEqual(one("te_io_due_full"), "value = gdp divide = 1200 multiply = scope:te_io_o.te_io_dues_rate")
        self.assertEqual(one("te_io_due_now"), "value = te_io_due_full multiply = scope:te_io_o.var:te_io_dq")
        self.assertIn("multiply = scope:te_io_o.var:te_io_dp } max = te_io_aid_most", one("te_io_aid_now"))
        self.assertEqual(one("te_io_aid_most"), "value = gdp divide = 600")
        self.assertIn("add = te_io_aid_now } divide = var:te_io_dp", one("te_io_dues_asked"))
        self.assertIn("min = 0 max = 1", one("te_io_dues_asked"))
        self.assertEqual(one("te_io_fund_most"), "value = var:te_io_dp multiply = 60")
        for name in ("te_io_due_full", "te_io_due_now", "te_io_aid_now", "te_io_relief_now", "te_io_refund_now"):
            self.assertNotIn("round", one(name))
        # The same members on both sides of each sum.
        collect = " ".join(block(EFFECTS, "te_io_dues_collect").split())
        self.assertIn("limit = { te_io_pays_dues = yes } te_io_dues_add = { N = te_io_wd V = te_io_due_now }", collect)
        self.assertIn("limit = { te_io_pays_dues = yes } add = te_io_due_full", one("te_io_dues_sum"))
        self.assertIn("limit = { te_io_brought = no te_io_aid_now > 0 } te_io_dues_add = { N = te_io_wg V = te_io_aid_now }", collect)

    def test_dues_are_in_the_budget_and_charged_once(self):
        """The month's sums become weekly lines, both by the same part; only a fund given back is paid at once."""
        dues = code("common/scripted_effects/te_io_dues_effects.txt")
        self.assertEqual(re.findall(r"add_treasury = (\S+)", dues), ["te_io_refund_now"])
        week = " ".join(block(EFFECTS, "te_io_dues_week").split())
        self.assertIn("value = { value = var:$M$ multiply = 84 divide = 365 }", week)
        self.assertTrue(week.startswith("set_variable = { name = te_io_v_$N$ value = 0 }"))
        bill = block(EFFECTS, "te_io_dues_bill")
        apply = block(EFFECTS, "te_io_dues_apply")
        for var, name, native in (("te_io_wd", "dud", "country_expenses_add"), ("te_io_wg", "dug", "country_tax_income_add")):
            self.assertIn(f"te_io_dues_week = {{ M = {var} N = {name} }}", bill)
            self.assertIn(f"has_variable = te_io_v_{name}", bill)
            self.assertIn(f"te_io_apply = {{ N = {name} }}", apply)
            self.assertIn(f"{native} = 1", block(code("common/static_modifiers/te_io_modifiers.txt"), f"te_io_mod_{name}"))
        # A multiplier is read against ROOT, which the month's pulse lacks: £1 a week, without a word in the log.
        self.assertIn("trigger_event = { id = te_io_events.16 }", bill)
        self.assertNotIn("te_io_apply", bill)
        self.assertIn("te_io_dues_apply = yes", block(code("events/te_io_events.txt"), "te_io_events.16"))
        # After every organization's month, and as the rule is switched off.
        month = block(EFFECTS, "te_io_month")
        self.assertGreater(month.index("te_io_dues_bill = yes"), month.index("te_io_org_month = yes"))
        self.assertIn("te_io_dues_bill = yes", block(EFFECTS, "te_io_teardown"))
        # War Aid reads the fund's relief from the budget, so it isn't taken off the gap again.
        aid = code("common/script_values/te_wa_values.txt")
        self.assertNotIn("te_io_", block(aid, "te_wa_by_script_now"))
        self.assertNotIn("te_wa_relief_now", block(aid, "te_wa_gap_now"))

    def test_what_the_fund_pays_leaves_it(self):
        pay = " ".join(block(EFFECTS, "te_io_fund_pay").split())
        self.assertIn("te_io_dues_add = { N = te_io_wg V = scope:te_io_paid }", pay)
        self.assertIn("name = te_io_fu subtract = scope:te_io_paid", pay)
        self.assertIn("max = scope:te_io_o.te_io_fund_now", block(VALUES, "te_io_relief_now"))

    def test_an_organization_that_ends_gives_its_fund_back_first(self):
        for name, last in (("te_io_dissolve", "every_country = {"), ("te_io_teardown", "destroy_container = yes")):
            body = block(EFFECTS, name)
            self.assertLess(body.index("te_io_fund_return = yes"), body.index(last, body.index("te_io_fund_return = yes")), name)
        self.assertIn("te_io_fund_return = yes", block(EFFECTS, "te_io_dues_month").split("te_io_dues_reckon")[0])
        # Shared among the same members as the sum it is divided by.
        for text in (block(EFFECTS, "te_io_fund_return"), block(VALUES, "te_io_gdp_sum")):
            self.assertIn("te_io_brought = no", text)

    def test_the_texts_figures_are_the_scripts(self):
        self.assertEqual(re.findall(r"value = (0\.\d+)", block(VALUES, "te_io_dues_rate")), ["0.1", "0.25"])
        for i, rate in ((2, "0.1%"), (3, "0.25%")):
            self.assertIn(rate, LOC[f"te_io_u_15_{i}"])
            self.assertIn(rate, LOC[f"te_io_u_15_{i}_tt"])
        self.assertIn("#positive_value 2%#! of its GDP a year", LOC["te_io_u_16_1_tt"])
        self.assertIn("divide = 240", block(VALUES, "te_io_relief_now"))  # 5% a year
        self.assertIn("#positive_value 5%#!", LOC["te_io_u_16_2_tt"])
        self.assertIn("five years of dues", LOC["te_io_u_16_2_tt"])

    def test_the_ai_weighs_a_change_as_it_would_the_rule(self):
        """What it thinks of the rule in force and of the one a motion would set differ only in which they read."""
        for name, rule in (("te_io_chair_view", "te_io_u_8"), ("te_io_veto_view", "te_io_u_2")):
            self.assertEqual(block(VALUES, name).replace(f"var:{rule}", "var:te_io_mv"), block(VALUES, name + "_new"), name)
        # The rule in force may be missing in an old save; the motion's figure never is.
        in_force = block(VALUES, "te_io_dues_view").replace("?= { this >= 2 }", ">= 2").replace("?=", "=")
        self.assertEqual(in_force.replace("var:te_io_u_15", "te_io_dues_next").replace("var:te_io_u_16", "te_io_use_next"),
                         block(VALUES, "te_io_dues_view_new"))


class SetsTest(unittest.TestCase):
    """The founding page's ready-made sets of rules."""

    def sets(self):
        out = {2: []}
        for n, body in re.findall(r"scope:te_io_set = (\d) \}(.*?)\n\t\}", block(EFFECTS, "te_io_set_apply"), re.S):
            out[int(n)] = [(int(a), int(b)) for a, b in re.findall(r"N = (\d+) C = (\d)", body)]
        return out

    def test_each_has_its_button_and_says_what_it_sets(self):
        sets = self.sets()
        self.assertEqual(set(sets), set(range(1, 7)))
        pressed = re.findall(r"ScriptedGui\.Execute\( GuiScope\.SetRoot\( GetPlayer\.MakeScope \)\.AddScope\( 'te_io_set', "
                             r"MakeScopeValue\( '\(CFixedPoint\)(\d)' \) \)\.End \)", GUI)
        self.assertEqual(sorted(map(int, pressed)), sorted(sets))
        for n, rules in sets.items():
            said = re.findall(r"\$te_io_u_(\d+)\$: #v \$te_io_u_(\d+)_(\d)\$", LOC[f"te_io_set_{n}_tt"])
            self.assertEqual([(int(a), int(c)) for a, _, c in said], rules, n)
            self.assertTrue(all(a == b for a, b, _ in said), n)
            for rule, choice in rules:
                self.assertLessEqual(choice, RULES[rule])

    def test_none_changes_a_rule_to_what_it_is_already(self):
        usual = {int(n): int(d) for n, d in re.findall(r"N = (\d+) D = (\d)", block(EFFECTS, "te_io_rules_usual"))}
        for n, rules in self.sets().items():
            for rule, choice in rules:
                if rule in usual:
                    self.assertNotEqual(choice, usual[rule], (n, rule))

    def test_a_rule_picked_by_hand_lets_go_of_the_set(self):
        self.assertIn("te_io_var_forget = { N = te_io_ps }", block(SGUIS, "te_io_rule_sgui"))
        self.assertIn("te_io_var_forget = { N = te_io_ps }", block(EFFECTS, "te_io_rule_picks_forget"))
        self.assertEqual({int(n) for n in re.findall(r"has_variable = te_io_p_(\d+)", block(TRIGGERS, "te_io_picks_none"))}, set(RULES))
        self.assertEqual({int(n) for n in re.findall(r"te_io_pick_forget = \{ N = (\d+) \}", block(EFFECTS, "te_io_rule_picks_forget"))}, set(RULES))


class MotionBarTest(unittest.TestCase):
    """The motion's box: right under the name, its bar's layers and its marks (owner's mock-up, 2027-01-01)."""

    LAYERS = ("against", "lean_against", "open", "lean_for", "for")

    def test_the_motion_follows_the_name(self):
        page = GUI[GUI.index("type te_io_org_page ="):GUI.index("type te_io_found_page =")]
        order = ("te_io_page_name", "te_io_page_motion", "te_io_sec_facts", "te_io_sec_gives", "te_io_sec_members")
        places = [page.index(f'"{key}"') for key in order]
        self.assertEqual(places, sorted(places))

    def test_the_largest_layer_is_drawn_first(self):
        bar = GUI[GUI.index("type te_io_vote_bar ="):GUI.index("type te_io_org_page =")]
        self.assertEqual(tuple(re.findall(r"ScriptValue\('te_io_bar_(\w+)'\)", bar)), self.LAYERS)
        for layer in self.LAYERS:
            self.assertIn("te_io_bar_all > 0", block(VALUES, f"te_io_bar_{layer}"))

    def test_a_mark_stands_where_the_motion_carries(self):
        """Votes for must pass te_io_mx for each against: mx / (mx + 1) of the votes cast, or all of them."""
        bar = GUI[GUI.index("type te_io_vote_bar ="):GUI.index("type te_io_org_page =")]
        marks = re.findall(r"'te_io_mx'\), '\(CFixedPoint\)(\d+)'.*?position = \{ (\d+) 0 \}", bar, re.S)
        self.assertEqual([int(mx) for mx, _ in marks], [1, 2, 1000])
        for mx, x in marks:
            self.assertAlmostEqual(int(x) + 1.5, 900 * int(mx) / (int(mx) + 1), delta=2)


if __name__ == "__main__":
    unittest.main()
