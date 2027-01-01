"""companions/late_start_1946: the large questions after 1955 (te_thaw46)."""
import re
import unittest

import test_late_start_1946 as shared

MOD = shared.MOD


def read(name: str) -> str:
    return re.sub(r"#.*", "", (MOD / name).read_text(encoding="utf-8-sig"))


class ThawTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.effects = read("common/scripted_effects/te_thaw46_effects.txt")
        cls.triggers = read("common/scripted_triggers/te_thaw46_triggers.txt")
        cls.pulse = read("common/on_actions/zz_te_thaw46_on_actions.txt")
        cls.files = {path.name: read(f"events/{path.name}") for path in (MOD / "events").glob("te_thaw46_*.txt")}
        cls.events = "\n".join(cls.files.values())
        cls.loc = (MOD / "localization/english/te_thaw46_l_english.yml").read_text(encoding="utf-8-sig")

    def body(self, name: str) -> str:
        return re.search(rf"^{re.escape(name)} = \{{\n(.*?)^\}}", self.events + "\n" + self.effects + "\n" + self.triggers, re.M | re.S)[1]

    def option(self, name: str) -> str:
        return next(o for o in re.findall(r"\n\toption = \{\n(.*?)\n\t\}", self.body(name.rsplit(".", 1)[0]), re.S) if f"name = {name}\n" in o)

    def test_every_event_is_sent(self):
        sent = set(re.findall(r"id = (te_thaw46\.\d+)", self.effects + self.events + self.pulse))
        self.assertEqual(set(re.findall(r"^(te_thaw46\.\d+) = \{", self.events, re.M)), sent)

    def test_everyone_named_has_a_template(self):
        known = set()
        for path in (MOD / "common/character_templates").glob("*.txt"):
            known |= set(re.findall(r"^(\w+) = \{", path.read_text(encoding="utf-8-sig"), re.M))
        named = set(re.findall(r"(?:has_template|template|WHO) = (te_\w+)", self.effects + self.events + self.triggers))
        self.assertGreater(len(named), 3)
        self.assertEqual(set(), named - known)

    def test_every_name_used_is_defined(self):
        """A modifier, effect, trigger or tooltip of this set that is misspelled does nothing and logs nothing."""
        script = self.effects + self.events + self.triggers + self.pulse
        modifiers = set(re.findall(r"^(te_thaw46_\w+) = \{", read("common/static_modifiers/te_thaw46_modifiers.txt"), re.M))
        self.assertEqual(modifiers, set(re.findall(r"add_modifier = \{ name = (te_thaw46_\w+)", script)))
        calls = set(re.findall(r"^\t+(te_thaw46_\w+) = (?:yes|no|\{)", script, re.M)) | set(re.findall(r"\{ (te_thaw46_\w+) = (?:yes|no)", script))
        defined = set(re.findall(r"^(te_thaw46_\w+) = \{", script, re.M))
        self.assertEqual(set(), calls - defined)
        self.assertEqual(defined, {name for name in defined if name in calls or re.search(rf"\b{name}\n", self.pulse)})
        keys = set(re.findall(r"^ ([\w.]+):0 ", self.loc, re.M))
        tips = set(re.findall(r"\b(te_thaw46_tt_\w+)", script))
        self.assertEqual(set(), tips - keys)
        self.assertEqual(set(), {key for key in keys if "_tt_" in key} - tips)

    def test_hungary_is_asked_only_inside_the_bloc(self):
        can_rise = self.body("te_thaw46_hungary_can_rise")
        for line in ("te_ecw_in_moscows_camp = yes", "is_at_war = no", "is_revolutionary = no"):
            self.assertIn(line, can_rise)
        self.assertIn("te_thaw46_hungary_can_rise = yes", self.body("te_thaw46.2"))

    def test_kadar_takes_office_after_the_laws(self):
        """The ruler goes with a law that changes the government, and a bloc can't be joined on the day the bar is lifted."""
        first = self.body("te_thaw46_tanks_in_budapest")
        self.assertNotIn("join_power_bloc", first + self.body("te_thaw46_party_returns"))
        self.assertIn("trigger_event = { id = te_thaw46.9 days = 3 }", first)
        self.assertIn("join_power_bloc = c:RUS", self.body("te_thaw46_seat_kadar"))

    def test_moscow_can_let_a_neutral_hungary_go_and_a_loyal_one_vote(self):
        self.assertIn("NOT = { global_var:te_thaw46_hungary ?= 4 }", self.option("te_thaw46.4.b"))
        self.assertIn("\t\t\tglobal_var:te_thaw46_hungary ?= 4", self.option("te_thaw46.4.c"))

    def test_tanks_in_warsaw_keep_budapest_quiet(self):
        self.assertIn("name = te_thaw46_warsaw_is_held value = yes days = 365", self.body("te_thaw46_tanks_in_warsaw"))
        self.assertIn("NOT = { has_global_variable = te_thaw46_warsaw_is_held }", self.body("te_thaw46_hungary_can_rise"))
        days = [int(re.search(rf"id = te_thaw46\.{event} days = (\d+)", self.effects)[1]) for event in (60, 61, 2)]
        self.assertLess(days[0] + days[1], days[2])

    def test_poland_leaves_only_when_moscow_lets_it(self):
        self.assertNotIn("te_thaw46_poland_leaves", self.events)
        self.assertIn("te_thaw46_poland_leaves = yes", self.body("te_thaw46_poland_is_let_go"))
        for letter, state in (("a", 1), ("c", 1), ("e", 3)):
            self.assertIn(f"global_var:te_thaw46_poland ?= {state}", self.option(f"te_thaw46.61.{letter}").split("trigger = {")[1].split("}")[0])

    def test_turkey_is_asked_only_about_rockets_it_had(self):
        home = self.option("te_thaw46.49.a")
        self.assertRegex(home, r"limit = \{ te_thaw46_rockets_in_turkey = yes \}[^}]*\n?.*id = te_thaw46\.56")
        self.assertIn("te_thaw46_rockets_in_turkey = yes", self.body("te_thaw46.56"))

    def test_the_wall_stands_on_its_conditions_and_not_on_a_date(self):
        self.assertIn("\t\tadd_modifier = { name = te_thaw46_behind_the_wall }\n", self.body("te_thaw46_wall_goes_up"))
        month = re.search(r"^te_thaw46_berlin_month = \{\n(.*?)^\}", self.pulse, re.M | re.S)[1]
        self.assertRegex(month.split("effect = {")[0], r"OR = \{\s+game_date < 1962\.1\.1\s+has_global_variable = te_thaw46_wall\s+\}")
        for line in ("NOT = { exists = c:GSV }", "te_ecw_is_communist = no", "te_ecw_in_moscows_camp = no"):
            self.assertIn(line, month)

    def test_no_wall_around_a_city_the_west_has_left(self):
        self.assertIn("te_ecw_berlin_result value = 2", self.option("te_thaw46.21.c"))
        self.assertIn("global_var:te_ecw_berlin_result ?= 2", self.body("te_thaw46_berlin_is_open"))

    def sent(self, number: int) -> str:
        """The block of the monthly pulse that sends Cuba's event."""
        month = re.search(r"^te_thaw46_cuba_month = \{\n(.*?)^\}", self.pulse, re.M | re.S)[1]
        return next(block for block in re.split(r"\n\t\tif = \{", month) if f"set_global_variable = te_thaw46_sent_{number}\n" in block)

    def tip(self, name: str) -> str:
        return re.search(rf"^ te_thaw46_tt_{name}:0 \"(.*)\"", self.loc, re.M)[1]

    def test_batistas_odds_are_those_the_tooltip_gives(self):
        fights = self.body("te_thaw46_batista_fights_on")
        self.assertEqual(["20", "80"], re.findall(r"^\t\t(\d+) = \{", fights, re.M))
        self.assertEqual(["55", "-55"], re.findall(r"add = (-?\d+)", fights))
        self.assertEqual(2, fights.count("limit = { global_var:te_thaw46_sierra < 45 }"))
        self.assertRegex(self.tip("fight_on"), "middle of the island, Batista survives one time in five.*in the mountains, three times in four")

    def test_the_rebels_strength_follows_both_decisions(self):
        """The picture on New Year's Eve has to be the one that the two tooltips promise."""
        start = {o: int(re.search(r"te_thaw46_sierra value = (\d+)", self.option(f"te_thaw46.40.{o}"))[1]) for o in "ab"}
        change = {o: int(re.search(r"te_thaw46_sierra add = (-?\d+)", self.option(f"te_thaw46.41.{o}"))[1]) for o in "abc"}
        strong = {a + b for a in start for b in change if start[a] + change[b] >= 45}
        self.assertEqual({"aa", "ac", "ba"}, strong)

    def test_the_landings_odds_are_those_the_tooltips_give(self):
        self.assertIn("{ WINS = 10 LOSES = 90 }", self.option("te_thaw46.45.a"))
        self.assertIn("one time in ten", self.tip("brigade"))
        self.assertIn("{ WINS = 80 LOSES = 20 }", self.option("te_thaw46.45.b"))
        self.assertIn("four times in five", self.tip("brigade_marines"))

    def test_castro_keeps_his_office_through_the_laws(self):
        turns = self.body("te_thaw46_cuba_turns")
        self.assertIn("trigger_event = { id = te_thaw46.51 days = 3 }", turns)
        self.assertIn("te_ecw_seat_ruler = { WHO = te_thaw46_CUB_fidel_castro }", self.body("te_thaw46.51"))

    def test_a_cuba_on_neither_side_is_left_alone(self):
        for option in ("te_thaw46.44.b", "te_thaw46.44.c", "te_thaw46.50.c"):
            self.assertIn("te_thaw46_cuba value = 4", self.option(option))
        self.assertIn("global_var:te_thaw46_cuba ?= 3", self.sent(45))
        self.assertIn("global_var:te_thaw46_cuba ?= 3", self.body("te_thaw46_can_send_rockets"))

    def test_what_comes_after_the_revolution_needs_castro(self):
        """The text is about him, so a Cuba that has lost him gets none of it."""
        for number in (44, 45):
            self.assertIn("te_thaw46_castro_rules = yes", self.sent(number))
        for number in (44, 45, 46, 50, 53):
            self.assertIn("te_thaw46_castro_rules = yes", self.body(f"te_thaw46.{number}"))
        self.assertIn("te_thaw46_castro_rules = yes", self.body("te_thaw46_can_send_rockets"))

    def test_rockets_need_two_armed_powers_and_cubas_consent(self):
        can_send = self.body("te_thaw46_can_send_rockets")
        for line in ("nd_is_armed = yes", "nd_believed_armed = yes", "te_ecw_powers_at_war = no", "te_ecw_is_communist = yes"):
            self.assertIn(line, can_send)
        for option in "ab":
            self.assertNotIn("te_thaw46_rockets_to_cuba", self.option(f"te_thaw46.47.{option}"))
            self.assertIn("te_thaw46_rockets_to_cuba = yes", self.option(f"te_thaw46.53.{option}"))
        self.assertNotIn("te_thaw46_rockets_to_cuba", self.option("te_thaw46.53.c"))

    def test_the_crisis_needs_the_treaty_itself(self):
        """If the treaty was never signed, or has ended, there is nothing to find on a photograph."""
        for block in (self.sent(48), self.body("te_thaw46.48"), self.body("te_thaw46.49")):
            self.assertIn("te_thaw46_rockets_stand = yes", block)

    def test_an_ultimatum_opens_a_crisis_only_where_one_can_open(self):
        for block in (self.option("te_thaw46.48.c"), self.body("te_thaw46_runs_the_line")):
            self.assertIn("nd_crisis_open = { TARGET = c:RUS PUBLIC = yes }", block)
            self.assertLess(block.index("nd_can_open_crisis_against = { TARGET = c:RUS }"), block.index("nd_crisis_open"))

    def test_turkeys_rockets_are_offered_only_if_they_are_there(self):
        self.assertIn("trigger = {\n\t\t\tte_thaw46_rockets_in_turkey = yes", self.option("te_thaw46.48.b"))
        for text in re.findall(r"^ (te_thaw46\.4[789]\.\w+):0 \"(.*)\"", self.loc, re.M):
            if "Turkey" in text[1]:
                self.assertIn(text[0], {"te_thaw46.47.d_turkey", "te_thaw46.49.d_quiet", "te_thaw46.49.d_turkey", "te_thaw46.48.b"})

    def test_the_rockets_next_door_leave_with_the_treaty(self):
        month = re.search(r"^te_thaw46_cuba_month = \{\n(.*?)^\}", self.pulse, re.M | re.S)[1]
        self.assertRegex(month.split("effect = {")[0], r"OR = \{\s+game_date < 1963\.1\.1\s+c:USA \?= \{ has_modifier = te_thaw46_rockets_next_door \}")
        self.assertRegex(month, r"limit = \{ te_thaw46_rockets_stand = no \}\s+c:USA \?= \{ te_ecw_drop_modifier = \{ NAME = te_thaw46_rockets_next_door \} \}")


if __name__ == "__main__":
    unittest.main()
