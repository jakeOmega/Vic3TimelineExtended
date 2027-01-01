"""The World Prize and the World Events window (docs/systems/mod_systems/world_events.md): what the text promises is what
the script does, every state of a card has its line, and one place decides who is shown an award."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def read(rel):
    return (ROOT / rel).read_text(encoding="utf-8-sig")


VALUES = read("common/script_values/te_world_event_values.txt")
EFFECTS = read("common/scripted_effects/te_world_event_effects.txt")
TRIGGERS = read("common/scripted_triggers/te_world_event_triggers.txt")
SGUIS = read("common/scripted_guis/te_world_event_sguis.txt")
CUSTOM = read("common/customizable_localization/te_world_event_custom_loc.txt")
MODIFIERS = read("common/static_modifiers/te_world_event_modifiers.txt")
EVENTS = read("events/te_world_prize_events.txt")
WINDOW = read("gui/te_world_events.gui")
LOC = {}
for _path in (ROOT / "localization/english").glob("te_*_l_english.yml"):
    LOC.update(re.findall(r'(?m)^ ([\w.]+):\d* "(.*)"', _path.read_text(encoding="utf-8-sig")))
CODES = {"fair": 1, "games": 2, "cup": 3}


def block(text, name):
    return re.search(rf"(?ms)^{re.escape(name)} = \{{.*?^\}}", text).group(0)


def constant(name):
    value = float(re.search(rf"(?m)^{name} = (-?[\d.]+)$", VALUES).group(1))
    return int(value) if value == int(value) else value


class PrizeTest(unittest.TestCase):
    def test_the_awards_rotate_every_two_years(self):
        self.assertEqual(constant("te_wp_gap"), 24)
        award = block(EFFECTS, "te_wp_award")
        self.assertRegex(award, r"(?s)te_wp_next = 3 \}\s*set_global_variable = \{ name = te_wp_next value = 1 \}")
        self.assertIn("change_global_variable = { name = te_wp_next add = 1 }", award)

    def test_the_founder_is_never_killed(self):
        """A dead character is deleted, and the prize's name with them."""
        found = block(EFFECTS, "te_wp_found")
        self.assertNotIn("kill_character", found)
        self.assertLess(found.index("set_character_as_executive"), found.index("place_character_in_void"))
        self.assertIn("set_character_immortal = yes", found)
        # every player hears of it
        self.assertRegex(found, r"(?s)limit = \{ is_player = yes \}\s*trigger_event = \{ id = te_world_prize_events\.1 \}")

    def test_the_draw_passes_each_share_of_what_is_left(self):
        award = block(EFFECTS, "te_wp_award")
        self.assertRegex(award, r"(?s)value = var:te_wp_sum\s*divide = global_var:te_wp_left\s*multiply = 100")
        self.assertIn("change_global_variable = { name = te_wp_left subtract = var:te_wp_sum }", award)

    def test_lobbying_costs_and_adds_what_it_says(self):
        cost, points = constant("te_wp_lobby_cost"), constant("te_wp_lobby_points")
        self.assertIn(f"#v {cost}#!", LOC["te_wp_lobby_tt"])
        self.assertIn(f"+{points}#! points", LOC["te_wp_lobby_tt"])
        self.assertIn(str(cost), LOC["te_wp_lobby_btn"])
        self.assertIn(f"We have {cost} ", LOC["te_wp_need_soft_tt"])

    def test_the_breakdown_prints_every_term_of_the_points(self):
        shown = LOC["te_wp_cand_tt"] + LOC["te_wp_cand_lum"]
        for term in re.findall(r"add = var:te_wp_(\w+)", block(VALUES, "te_wp_points")):
            with self.subTest(term=term):
                self.assertIn(f"Var('te_wp_{term}')", shown)

    def test_a_refusal_always_has_its_reason(self):
        """The owner, 2026-12-22: the event must show why one would send the prize back."""
        tests = re.findall(r"(te_wp_awkward_\w+) = yes", block(TRIGGERS, "te_wp_awkward"))
        why = block(CUSTOM, "te_wp_why_line")
        self.assertEqual(len(tests), 3)
        for name in tests:
            self.assertIn(f"{name} = yes", why)
        self.assertIn("te_wp_why_line", LOC["te_world_prize_events.3.d"])
        give = block(EFFECTS, "te_wp_give")
        self.assertRegex(give, r"(?s)te_wp_awkward = yes \} \}\s*trigger_event = \{ id = te_world_prize_events\.3 \}")
        accept, refuse = re.findall(r"(?ms)^\toption = \{.*?^\t\}", block(EVENTS, "te_world_prize_events.3"))
        self.assertIn("te_wp_embarrass = yes", accept)
        self.assertIn("te_wp_refuse = yes", refuse)
        # a win nobody minds offers no refusal
        self.assertNotIn("te_wp_refuse", block(EVENTS, "te_world_prize_events.2"))

    def test_the_texts_state_the_modifiers(self):
        self.assertIn("country_prestige_mult = 0.05", block(MODIFIERS, "te_wp_laureate"))
        self.assertIn("country_prestige_mult = 0.02", block(MODIFIERS, "te_wp_seat_here"))
        self.assertIn("country_prestige_mult = -0.1", block(MODIFIERS, "te_wp_peace_broken"))
        for key in ("te_wp_win_sci", "te_wp_win_art"):
            self.assertIn("+5%#! [concept_prestige] for four years", LOC[key])
            self.assertIn(f"rises by #v {constant('te_wp_won_appeal')}#!", LOC[key])
        self.assertIn(f"falls by #N {-constant('te_wp_refused_appeal')}#!", LOC["te_wp_refuse_tt"])
        self.assertIn("+2%#! [concept_prestige]", LOC["concept_te_world_prize_desc"])
        self.assertIn(f"loses #P {-constant('te_wp_peace_infamy')}#!", LOC["te_wp_win_peace"])

    def test_one_place_tells_the_players_of_an_award(self):
        """So that a setting for how often it shows, if play asks for one, has one line to change."""
        self.assertEqual(len(re.findall(r"post_notification = te_wp_awarded", EFFECTS)), 1)
        # posted from the world's monthly pulse, whose ROOT is no country: a ROOT read prints nothing
        self.assertNotIn("ROOT.", LOC["notification_te_wp_awarded_desc"])
        for number in (2, 3, 4):
            self.assertEqual(EFFECTS.count(f"trigger_event = {{ id = te_world_prize_events.{number} }}"), 1)


class WindowTest(unittest.TestCase):
    def test_the_bid_and_standing_buttons_reach_their_event(self):
        bid, standing = block(SGUIS, "te_we_bid_sgui"), block(SGUIS, "te_we_standing_sgui")
        for key, code in CODES.items():
            for tier in (1, 2, 3):
                op = code * 10 + tier
                with self.subTest(op=op):
                    self.assertRegex(bid, rf"scope:op = {op} \}}\s*te_we_can_bid = \{{ E = {key} TIER = {tier} \}}")
                    self.assertRegex(bid, rf"scope:op = {op} \}}\s*ch_we_place_bid = \{{ E = {key} TIER = {tier} \}}")
                    self.assertIn(f"Localize('te_we_bid_{key}_{tier}_tt')", WINDOW)
                    self.assertIn(f"'(CFixedPoint){op}'", WINDOW)
            self.assertRegex(standing, rf"scope:op = {code}0 \}}\s*remove_variable = ch_we_{key}_standing")
            for value in (1, 2):
                self.assertRegex(standing, rf"scope:op = {code}{value} \}}\s*set_variable = "
                                           rf"\{{ name = ch_we_{key}_standing value = {value} \}}")

    def test_the_bid_hover_states_cost_weight_and_what_comes_back(self):
        ours = read("common/script_values/ch_world_event_values.txt")
        get = lambda name: re.search(rf"(?m)^{name} = ([\d.]+)$", ours).group(1)
        for key in CODES:
            for tier in (1, 2, 3):
                with self.subTest(event=key, tier=tier):
                    text = LOC[f"te_we_bid_{key}_{tier}_tt"]
                    self.assertIn(f"We spend #v {get(f'ch_we_bid_cost_{tier}')}#!", text)
                    self.assertIn(f"#v {get(f'ch_we_refund_{tier}')}#! comes back", text)
                    self.assertIn(f"Size of the Bid: #v {get(f'ch_we_bid_weight_{tier}')}#!", text)

    def test_every_state_of_a_card_has_its_line_and_chip(self):
        for key in CODES:
            modes = set(re.findall(r"value = ([0-5])$", block(VALUES, f"te_we_{key}_mode"), re.M))
            self.assertEqual(modes, set("012345"))
            for mode in modes:
                self.assertIn(f"te_we_{key}_l{mode}", LOC)
                # 2 is bid or no bid; 0 has the line alone, the event's description being its name's hover
                if mode not in "02":
                    self.assertIn(f"ScriptValue('te_we_{key}_mode'), '(CFixedPoint){mode}'", WINDOW)

    def test_the_calendar_compares_years_as_numbers(self):
        """`var:x = { value = ... }` in a limit opens a scope and is true for every year (seen in game 2026-12-23)."""
        for name in ("te_we_mark", "te_we_mark_prize"):
            self.assertNotRegex(block(EFFECTS, name), r"var:te_wy_y = \{")
            self.assertRegex(block(EFFECTS, name), r"(?s)var:te_wy_y >= (\S+)\s*var:te_wy_y <= \1")

    def test_a_chosen_host_leaves_no_call_on_the_calendar(self):
        """The 1946 and 2026 starts choose some hosts more than ch_we_build_months ahead."""
        self.assertRegex(block(EFFECTS, "te_we_mark"), r"global_var:ch_we_\$E\$_stage < 2")
        calls = re.findall(r"te_we_mark = \{ E = (\w+) N = (\d) K = \d CYCLE", EFFECTS)
        self.assertEqual(set(calls), {("fair", "1"), ("games", "2"), ("cup", "3")})

    def test_nothing_is_said_before_there_is_something_to_say(self):
        self.assertLess(block(CUSTOM, "te_wp_founder_line").index("te_wp_founder_none"),
                        block(CUSTOM, "te_wp_founder_line").index("te_wp_founder_gone"))
        for n in (1, 2, 3, 4):
            shown = WINDOW.index(f"ScriptValue('te_we_past_any_{n}')")
            self.assertLess(shown, WINDOW.index(f"GetList('te_we_past_{n}')"))
        for key in CODES:
            self.assertIn("te_cultural_hegemony_on = yes", block(VALUES, f"te_we_{key}_mode"))

    def test_every_custom_loc_line_exists(self):
        for key in re.findall(r"localization_key = ([\w.]+)", CUSTOM):
            with self.subTest(key=key):
                self.assertIn(key, LOC)

    def test_every_recorded_outcome_has_its_words(self):
        result = block(CUSTOM, "te_wr_result")
        codes = {1, 2, 3, 4} | {int(n) for n in re.findall(r"OUT = (\d+)", EFFECTS)}
        codes |= {int(n) for n in re.findall(r"name = te_wr_out value = (\d+)", EFFECTS)}
        for code in codes - {1}:
            with self.subTest(code=code):
                self.assertIn(f"var:te_wr_out ?= {code} ", result)
        self.assertTrue(all(f"te_wr_out_{code}" in LOC for code in codes))

    def test_the_oldest_record_goes_past_the_cap(self):
        body = block(EFFECTS, "te_we_log_add")
        cap = int(re.search(r"(?m)^te_we_log_max = (\d+)", VALUES).group(1))
        self.assertIn(f"variable = te_we_log count >= {cap + 1} ", body)
        # A card may still list the record: all four are written before it is destroyed.
        for group in (1, 2, 3, 4):
            self.assertLess(body.index(f"te_we_past_write = {{ GRP = {group} }}"), body.index("destroy_container"))

    def test_no_script_uses_variable_list_size(self):
        """Its `target` key fails to load, and the limit around it then never passes."""
        for folder in ("common", "events"):
            for path in sorted((ROOT / folder).rglob("*.txt")):
                text = re.sub(r"#.*", "", path.read_text(encoding="utf-8-sig"))
                self.assertNotRegex(text, r"\bvariable_list_size\b|_variable_list_size\b", str(path))

    def test_the_lists_wait_for_the_store(self):
        """A read of te_we_store before the first month would log an error every frame."""
        self.assertIn("has_global_variable = te_we_store", block(VALUES, "te_we_ready"))
        for match in re.finditer(r"datamodel = \"\[GetGlobalVariable\('te_we_store'\)", WINDOW):
            before = WINDOW[:match.start()]
            self.assertGreater(before.rfind("ScriptValue('te_we_ready')"), len(before) - 1600)

    def test_the_window_opens_from_three_places(self):
        self.assertIn("te_world_events_popup = {}", read("gui/te_popups.gui"))
        for path in ("gui/00_te_alert_clicks.gui", "gui/te_luminaries.gui",
                     "gui/journal_entry_widgets/cultural_hegemony_widget.gui"):
            with self.subTest(path=path):
                self.assertRegex(read(path), r"GetVariableSystem\.Set\( ?'te_popup', 'world_events' ?\)")

    def test_the_line_on_another_countrys_tab_takes_no_side(self):
        for key in ("je_te_wp_row", "je_te_wp_row_tt", "te_wp_status_off", "te_wp_status_wait", "te_wp_status_next"):
            self.assertIsNone(re.search(r"\b(we|our|us)\b", LOC[key], re.I))


if __name__ == "__main__":
    unittest.main()
