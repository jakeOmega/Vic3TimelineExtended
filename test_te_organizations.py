"""International organizations (docs/systems/mod_systems/organizations.md): off unless switched on, the window's figures are
the modifiers', every code a script writes has its words, every button's number means the same on both sides, and what
the system puts on a country comes off again."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def read(rel):
    return (ROOT / rel).read_text(encoding="utf-8-sig")


def code(rel):
    return re.sub(r"#[^\n]*", "", read(rel))


VALUES = code("common/script_values/te_io_values.txt")
EFFECTS = code("common/scripted_effects/te_io_effects.txt")
TRIGGERS = code("common/scripted_triggers/te_io_triggers.txt")
SGUIS = code("common/scripted_guis/te_io_sguis.txt")
CUSTOM = code("common/customizable_localization/te_io_custom_loc.txt")
MODIFIERS = code("common/static_modifiers/te_io_modifiers.txt")
ON_ACTIONS = code("common/on_actions/te_io_on_actions.txt")
MESSAGES = code("common/messages/te_io_messages.txt")
EVENTS = code("events/te_io_events.txt")
GUI = read("gui/te_organizations.gui")
GOODS = ("oil", "rubber", "coffee", "tea", "sugar", "copper")


def loc():
    out = {}
    for path in (ROOT / "localization/english").glob("te_*_l_english.yml"):
        for m in re.finditer(r'^ ([\w.]+):\d* "(.*)"\s*$', path.read_text(encoding="utf-8-sig"), re.M):
            out[m.group(1)] = m.group(2)
    return out


LOC = loc()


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


class SwitchTest(unittest.TestCase):
    """Nothing runs in a game that hasn't asked for it (the owner, 2026-12-25)."""

    def test_the_rule_is_off_by_default_and_read_as_enabled(self):
        rule = block(code("common/game_rules/extra_game_rules.txt"), "te_organizations_rule")
        self.assertIn("default = te_organizations_disabled", rule)
        self.assertEqual(block(TRIGGERS, "te_io_on").split(), ["has_game_rule", "=", "te_organizations_enabled"])

    def test_every_hook_asks_the_switch_first(self):
        hooks = re.findall(r"^(te_io_\w+) = \{", ON_ACTIONS, re.M)
        self.assertEqual(len(hooks), 5)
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
        """The civil war hook alone, which asks the switch itself."""
        calls = set()
        for folder in ("common", "events"):
            for path in (ROOT / folder).rglob("*.txt"):
                if "te_io_" in path.name:
                    continue
                text = path.read_text(encoding="utf-8-sig")
                if "te_io_" in text:
                    calls |= {(path.name, x) for x in re.findall(r"\b(te_io_\w+) = yes", re.sub(r"#[^\n]*", "", text))}
        self.assertEqual({c for c in calls if c[0] != "te_nation_generated_effects.txt"},
                         {("te_civil_war_on_actions.txt", "te_io_repair_after_civil_war"),
                          ("te_system_alerts.txt", "te_io_on")})


class ModifierTest(unittest.TestCase):
    PARTS = ("def", "trd", "con", "seat", "charter") + GOODS

    def test_each_part_has_its_modifier_its_multiplier_and_its_call(self):
        refresh = block(EFFECTS, "te_io_refresh")
        for part in self.PARTS:
            with self.subTest(part=part):
                block(MODIFIERS, f"te_io_mod_{part}")
                self.assertIn(f"te_io_mult_{part} = {{ value = var:te_io_v_{part} }}", VALUES)
                self.assertIn(f"set_variable = {{ name = te_io_v_{part} value = 0 }}", refresh)
                self.assertIn(f"te_io_apply = {{ N = {part} }}", refresh)
                self.assertIn(f"te_io_mod_{part}", LOC)
        self.assertEqual(set(re.findall(r"^te_io_mod_(\w+) =", MODIFIERS, re.M)), set(self.PARTS))

    def test_the_windows_figures_are_the_modifiers(self):
        def figure(part, field):
            return float(re.search(rf"{field} = (-?[\d.]+)", block(MODIFIERS, f"te_io_mod_{part}")).group(1))

        def shown(name):
            return float(re.search(r"multiply = ([\d.]+)", block(VALUES, f"te_io_show_{name}")).group(1))

        for part, field, name, scale in (
                ("def", "unit_defense_mult", "2", 100), ("def", "country_diplomatic_play_maneuvers_add", "5", 1),
                ("trd", "state_trade_advantage_mult", "5", 100), ("trd", "state_trade_capacity_mult", "5", 100),
                ("con", "country_prestige_mult", "3", 100), ("con", "country_infamy_decay_mult", "5", 100),
                ("con", "country_improve_relations_speed_mult", "10", 100),
                ("charter", "country_authority_cost_add", "authority", 1)):
            with self.subTest(part=part, field=field):
                self.assertAlmostEqual(figure(part, field) * scale, shown(name))
        for good in GOODS:
            self.assertAlmostEqual(figure(good, f"country_{good}_export_tariffs_rate_add") * 100, shown("duty"))
            self.assertAlmostEqual(figure(good, "state_export_advantage_mult") * 100, shown("export"))
        self.assertEqual(figure("seat", "country_influence_cost_add"), number(VALUES, "te_io_seat_influence"))

    def test_the_texts_figures_are_the_scripts(self):
        self.assertEqual(float(LOC["te_io_join_at_n"]), number(VALUES, "te_io_join_at"))
        seat = f"{number(VALUES, 'te_io_seat_influence'):.0f}"
        for key in ("te_io_need_influence", "te_io_join_tt"):
            self.assertIn(seat, LOC[key])
        self.assertIn("takes another 25 ", LOC["te_io_page_charter_tt"])
        refuse = block(EFFECTS, "te_io_refuse")
        self.assertEqual(re.findall(r"value = (-\d+)", refuse), ["-25", "-5"])
        self.assertIn("by #negative_value 5#!", LOC["te_io_ev_bound_no"])
        self.assertIn("by #negative_value 25#!", LOC["te_io_ev_bound_yes"])
        self.assertIn("months = 60", refuse)
        self.assertIn("value = 15", block(EFFECTS, "te_io_answer"))
        self.assertIn("#positive_value 15#!", LOC["te_io_answer_tt"])
        self.assertIn("value = -10 }", block(EFFECTS, "te_io_part"))
        self.assertEqual(number(VALUES, "te_io_max"), 14)
        self.assertIn("fourteen", LOC["te_io_need_room"])
        self.assertEqual(number(VALUES, "te_io_found_min"), 2)

    def test_the_teardown_refreshes_everyone_with_a_seat(self):
        """The refresh reads the switch, so with the rule off every figure is 0 and every modifier goes."""
        self.assertIn("te_io_refresh = yes", block(EFFECTS, "te_io_teardown"))
        self.assertIn("te_io_on = yes", block(EFFECTS, "te_io_refresh"))


class WordsTest(unittest.TestCase):
    def codes(self, name, var):
        return {int(c) for c in re.findall(rf"var:{var} \??= (\d+)", block(CUSTOM, name))}

    def test_every_name_the_script_can_pick_has_words(self):
        """te_io_name_pick: the good, the region, 6 for the Arab League, 7 and 8 by circle, 10 in general."""
        want = {400 + g for g in range(1, 7)}
        want |= {100 * k + rg for k in (1, 2, 3) for rg in range(1, 6)} | {100 * k + 10 for k in (1, 2, 3)}
        want |= {306, 307, 308}
        self.assertEqual(self.codes("te_io_name", "te_io_nm"), want)
        self.assertEqual(self.codes("te_io_ev_name", "te_io_ev_nm"), want)

    def test_every_motion_has_words(self):
        self.assertEqual(set(re.findall(r"te_io_motion = \{ M = (\d) \}", EFFECTS + SGUIS)), set("123456"))
        self.assertEqual(self.codes("te_io_motion_t", "te_io_mt"), set(range(1, 7)))
        self.assertEqual(self.codes("te_io_ev_what", "te_io_ev_mt"), set(range(1, 7)))

    def test_every_key_the_custom_loc_picks_exists(self):
        for key in re.findall(r"localization_key = (\w+)", CUSTOM):
            self.assertIn(key, LOC)

    def test_a_notices_words_read_the_player_and_not_a_container(self):
        for name in ("te_io_ev_name", "te_io_ev_what", "te_io_ev_kind", "te_io_ev_bound"):
            for key in re.findall(r"localization_key = (\w+)", block(CUSTOM, name)):
                self.assertNotIn("ScriptContainer", LOC[key], key)

    def test_every_message_sent_is_defined_and_worded(self):
        sent = set(re.findall(r"MSG = (te_io_msg_\w+)", EFFECTS))
        self.assertEqual(sent, set(re.findall(r"^(te_io_msg_\w+) =", MESSAGES, re.M)))
        for name in sent:
            for part in ("name", "desc", "tooltip"):
                self.assertIn(f"notification_{name}_{part}", LOC)

    def test_every_refusal_has_words(self):
        for key in set(re.findall(r"text = (te_io_\w+)", TRIGGERS + SGUIS)):
            self.assertIn(key, LOC)


class ButtonsTest(unittest.TestCase):
    def ops(self, sgui):
        found = set()
        for call in re.findall(r"Execute\( (GuiScope[^\n]*?\.End) \)", GUI):
            names = set(re.findall(r"AddScope\( '(\w+)'", call))
            op = re.search(r"\(CFixedPoint\)(\d+)", call)
            if names == set(block(SGUIS, sgui).split("saved_scopes = {")[1].split("}")[0].split()) and op:
                found.add(int(op.group(1)))
        return found

    def test_every_action_the_window_sends_is_answered(self):
        body = block(block(SGUIS, "te_io_act_sgui"), "effect")
        self.assertEqual(self.ops("te_io_act_sgui"), {int(x) for x in re.findall(r"scope:op = (\d+)", body)})
        self.assertEqual(self.ops("te_io_row_sgui"), {1, 2})

    def test_the_founding_pages_choices(self):
        want = {1} | set(range(11, 15)) | set(range(21, 26)) | set(range(31, 37))
        self.assertEqual(self.ops("te_io_pick_sgui"), want)

    def test_the_window_never_previews_an_effect(self):
        """A button's effect creates and destroys containers; its tooltip says in words what it does."""
        self.assertNotIn("ExecuteTooltip", GUI)

    def test_no_ai_presses_a_button(self):
        self.assertEqual(SGUIS.count("ai_is_valid = { always = no }"), len(re.findall(r"^te_io_\w+ = \{", SGUIS, re.M)))


class VotesTest(unittest.TestCase):
    """te_io_needed against the text: more for than against, or two for each one against."""

    @staticmethod
    def needed(motion, against):
        return max(against * 2 if motion in (2, 4) else against + 1, 1)

    def test_the_value_is_the_rule(self):
        body = " ".join(block(VALUES, "te_io_needed").split())
        self.assertEqual(body, "value = var:te_io_x if = { limit = { OR = { var:te_io_mt = 2 var:te_io_mt = 4 } } "
                               "multiply = 2 } else = { add = 1 } min = 1")
        self.assertEqual([self.needed(1, 0), self.needed(1, 3), self.needed(2, 0), self.needed(4, 3)], [1, 4, 1, 6])

    def test_nobody_votes_on_their_own_expulsion(self):
        self.assertRegex(block(TRIGGERS, "te_io_waits"), r"var:te_io_mt = 4 \}\s*NOT = \{ var:te_io_mw = scope:\$C\$ \}")


class EventsTest(unittest.TestCase):
    def test_a_players_answer_is_the_players(self):
        """Each option that acts names root as the country in hand: the effect that sent it may have gone on."""
        for effect in ("te_io_join = yes", "te_io_answer = yes", "te_io_refuse = yes"):
            at = EVENTS.index(effect)
            self.assertIn("root = { save_scope_as = te_io_c }", EVENTS[EVENTS.rindex("option = {", 0, at):at])


if __name__ == "__main__":
    unittest.main()
