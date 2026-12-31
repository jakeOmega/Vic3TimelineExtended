"""Leagues for a Cause: international organizations with purpose 6 (docs/systems/mod_systems/leagues.md)."""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).parent


def code(rel):
    return re.sub(r"#[^\n]*", "", (ROOT / rel).read_text(encoding="utf-8-sig"))


def block(text, name):
    """The body of a top-level entity."""
    m = (re.search(rf"^{re.escape(name)} = \{{([^\n]+)\}}$", text, re.M)
         or re.search(rf"^{re.escape(name)} = \{{(.*?)^\}}", text, re.M | re.S))
    assert m, name
    return m.group(1)


def flat(text):
    return " ".join(text.split())


TRIGGERS = code("common/scripted_triggers/te_io_league_triggers.txt")
VALUES = code("common/script_values/te_io_league_values.txt")
EFFECTS = code("common/scripted_effects/te_io_league_effects.txt")
MODIFIERS = code("common/static_modifiers/te_io_modifiers.txt")
IO_TRIGGERS = code("common/scripted_triggers/te_io_triggers.txt")
IO_EFFECTS = code("common/scripted_effects/te_io_effects.txt")
CUSTOM = code("common/customizable_localization/te_io_custom_loc.txt")
SGUIS = code("common/scripted_guis/te_io_sguis.txt")
EVENTS = code("events/te_io_events.txt")
HISTORY = code("common/history/extra_history.txt")
GUI = (ROOT / "gui/te_organizations.gui").read_text(encoding="utf-8-sig")
LOC = {}
for name in ("te_miscellaneous", "te_events", "te_modifiers", "te_notifications"):
    LOC.update(re.findall(r'^ ([\w.]+):\d* "(.*)"$', (ROOT / f"localization/english/{name}_l_english.yml").read_text(encoding="utf-8-sig"), re.M))

CAUSES = (1, 2, 3, 4)
RIVAL = {1: 2, 2: 1, 3: 4, 4: 3}


def laws(cause):
    return set(re.findall(r"law_type:law_(\w+)", block(TRIGGERS, f"te_io_lg_holds_{cause}")))


def chance(modifier):
    found = re.findall(r"country_enactment_success_chance_law_(\w+)_add = (-?[\d.]+)", block(MODIFIERS, modifier))
    return {law: float(figure) for law, figure in found}


class CauseTest(unittest.TestCase):
    def test_each_modifier_names_its_causes_laws(self):
        """A seat guards against the rival's laws; a campaign and the tide help the cause's own."""
        for cause in CAUSES:
            with self.subTest(cause=cause):
                self.assertEqual(chance(f"te_io_mod_lg{cause}"), dict.fromkeys(laws(RIVAL[cause]), -0.1))
                self.assertEqual(chance(f"te_io_mod_xlg{cause}"), dict.fromkeys(laws(cause), 0.1))
                self.assertEqual(chance(f"te_io_mod_t{cause}"), dict.fromkeys(laws(cause), 0.01))

    def test_every_law_is_registered_and_worded(self):
        types = code("common/modifier_type_definitions/mod_entity_modifier_types.txt")
        for law in set().union(*map(laws, CAUSES)):
            name = f"country_enactment_success_chance_law_{law}_add"
            self.assertIn(f"{name} = {{", types)
            self.assertIn(name, LOC)
            self.assertIn(f"{name}_desc", LOC)

    def test_rivals_are_rivals_both_ways(self):
        pairs = re.findall(r"var:te_io_lg \?= (\d) \}\s+te_io_lg_holds_(\d) = yes", block(TRIGGERS, "te_io_lg_holds_rival"))
        self.assertEqual({int(a): int(b) for a, b in pairs}, RIVAL)

    def test_no_law_serves_two_rivals(self):
        for cause in CAUSES:
            self.assertFalse(laws(cause) & laws(RIVAL[cause]))

    def test_a_league_for_one_faith_counts_its_countries_alone(self):
        for value in ("te_io_lg_people_all", "te_io_lg_wealth_all"):
            self.assertIn("te_io_lg_kin = yes", block(VALUES, value))
        self.assertIn("te_io_lg_kin = yes", block(TRIGGERS, "te_io_lg_target"))
        self.assertIn("te_io_lg_kin = yes", block(TRIGGERS, "te_io_lg_holds"))


class SeatTest(unittest.TestCase):
    def test_who_gives_the_law_up_loses_the_seat_and_a_player_hears_first(self):
        self.assertIn("te_io_lg_holds = yes", block(IO_TRIGGERS, "te_io_may_sit"))
        month = flat(block(IO_EFFECTS, "te_io_month"))
        self.assertIn("te_io_lg_lapse = yes te_io_prune = yes", month)

    def test_a_league_has_no_other_purpose(self):
        pick = block(EFFECTS, "te_io_lg_pick")
        for k in (1, 2, 3, 4):
            self.assertIn(f"te_io_var_forget = {{ N = te_io_pk_{k} }}", pick)
        self.assertIn("te_io_lg_unpick = yes", SGUIS)

    def test_multipliers_and_calls_match_the_modifiers(self):
        """Each figure a refresh or the tide's event sets has its value, its modifier, its zero and its words."""
        put, zero = block(EFFECTS, "te_io_lg_put"), block(EFFECTS, "te_io_lg_zero")
        feel = block(EFFECTS, "te_io_lg_tides_feel")
        seats = [f"{part}{cause}" for part in ("lg", "xlg") for cause in CAUSES] + ["lgc"]
        for part in seats + [f"t{cause}" for cause in CAUSES]:
            with self.subTest(part=part):
                block(MODIFIERS, f"te_io_mod_{part}")
                self.assertIn(f"te_io_mult_{part} = {{ value = var:te_io_v_{part} }}", VALUES)
                self.assertIn(f"te_io_mod_{part}", LOC)
                self.assertIn(f"te_io_apply = {{ N = {part} }}", put if part in seats else feel)
                self.assertIn(f"set_variable = {{ name = te_io_v_{part} value = 0 }}", zero if part in seats else feel)

    def test_the_windows_figures_are_the_modifiers(self):
        shown = {name: float(re.search(r"multiply = ([\d.]+)(?: \})?$", flat(block(VALUES, f"te_io_show_{name}"))).group(1))
                 for name in ("6_3", "6_10", "push_3", "push_10", "push_25")}
        for cause in CAUSES:
            seat, campaign = (block(MODIFIERS, f"te_io_mod_{part}{cause}") for part in ("lg", "xlg"))
            self.assertIn(f"country_legitimacy_base_add = {shown['6_3']:g}\n", seat)
            self.assertIn(f"_add = -{shown['6_10'] / 100:g}\n", seat)
            self.assertIn(f"country_prestige_mult = -{shown['push_3'] / 100:g}\n", campaign)
            self.assertIn(f"_add = {shown['push_10'] / 100:g}\n", campaign)
            self.assertEqual(set(re.findall(r"state_pop_support_movement_\w+ = ([\d.]+)", campaign)), {f"{shown['push_25'] / 100:g}"})


class TideAndWinTest(unittest.TestCase):
    def test_a_sized_modifier_waits_for_the_countrys_own_event(self):
        """add_modifier reads its multiplier against ROOT."""
        self.assertIn("te_io_lg_tides_feel = yes", block(EVENTS, "te_io_events.9"))
        self.assertNotIn("te_io_lg_tides_feel = yes", EFFECTS + IO_EFFECTS)

    def test_the_words_give_the_real_figures(self):
        tide = block(VALUES, "te_io_lg_tide")
        most = re.search(r"max = (\d+)", tide).group(1)
        step = re.search(r"divide = (\d+)", tide).group(1)
        start = re.search(r"te_io_lg_close_from = (\d+)", VALUES).group(1)
        end = re.search(r"te_io_lg_close_at = (\d+)", VALUES).group(1)
        text = LOC["te_io_lg_line_tt"]
        for words in (f"Each {step}% of the world", f"up to {most}%", f"at {start}% or less closes at {end}%"):
            self.assertIn(words, text)
        self.assertIn("country_prestige_mult = 0.1\n", block(MODIFIERS, "te_io_lg_victor"))

    def test_a_league_that_began_ahead_never_wins(self):
        self.assertIn("te_io_lg_can_win = yes", block(EFFECTS, "te_io_lg_year"))
        self.assertIn("var:te_io_lg_0 <= te_io_lg_close_from", block(TRIGGERS, "te_io_lg_can_win"))

    def test_the_teardown_takes_everything_off(self):
        self.assertIn("te_io_lg_teardown = yes", block(IO_EFFECTS, "te_io_teardown"))
        gone = block(EFFECTS, "te_io_lg_teardown")
        for cause in CAUSES:
            self.assertIn(f"te_io_lg_end_tide = {{ N = t{cause} }}", gone)
            self.assertIn(f"te_io_var_forget = {{ N = te_io_lg_j_{cause} }}", gone)
        self.assertIn("remove_modifier = te_io_lg_victor", gone)


class HolyAllianceTest(unittest.TestCase):
    def test_only_a_new_game_makes_it_and_once(self):
        self.assertIn("te_io_lg_holy", HISTORY)
        made = flat(block(EFFECTS, "te_io_lg_holy_make"))
        self.assertIn("has_global_variable = te_io_lg_holy", made)
        self.assertIn("remove_global_variable = te_io_lg_holy", made)
        self.assertIn("te_io_lg_holy_make = yes", block(IO_EFFECTS, "te_io_month"))
        for tag in ("AUS", "PRU"):
            self.assertIn(f"te_io_lg_holy_seat = {{ C = {tag} }}", made)


class WordsTest(unittest.TestCase):
    def test_each_cause_has_its_words_and_its_button(self):
        for cause in CAUSES:
            for key in (f"te_io_lg_c_{cause}", f"te_io_lg_c_{cause}_tt", f"te_io_lg_laws_{cause}", f"te_io_nm_60{cause}"):
                self.assertIn(key, LOC)
            self.assertIn(f"'(CFixedPoint)6{cause}'", GUI)
            for law in laws(cause):
                self.assertIn(f"'law_{law}'", LOC[f"te_io_lg_c_{cause}_tt"])
                self.assertIn(f"'law_{law}'", LOC[f"te_io_lg_laws_{cause}"])

    def test_a_league_campaigns_where_others_act(self):
        """One button or the other: op 3 acts against a country, op 5 campaigns in it."""
        row = flat(block(SGUIS, "te_io_row_sgui"))
        self.assertIn("limit = { scope:op ?= 3 } te_io_opposes = yes te_io_is_league = no", row)
        self.assertIn("limit = { scope:op ?= 5 } te_io_is_league = yes", row)
        custom = flat(block(CUSTOM, "te_io_motion_t"))
        self.assertLess(custom.index("te_io_motion_5_cause"), custom.index("localization_key = te_io_motion_5 "))
        # A past motion's record has no te_io_k, so it says itself that it was a league's.
        self.assertRegex(custom, r"has_variable = te_io_hg\s+AND = \{\s+has_variable = te_io_k\s+te_io_is_league = yes")


if __name__ == "__main__":
    unittest.main()
