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

    def test_the_wall_stands_on_its_conditions_and_not_on_a_date(self):
        self.assertIn("\t\tadd_modifier = { name = te_thaw46_behind_the_wall }\n", self.body("te_thaw46_wall_goes_up"))
        month = re.search(r"^te_thaw46_berlin_month = \{\n(.*?)^\}", self.pulse, re.M | re.S)[1]
        self.assertRegex(month.split("effect = {")[0], r"OR = \{\s+game_date < 1962\.1\.1\s+has_global_variable = te_thaw46_wall\s+\}")
        for line in ("NOT = { exists = c:GSV }", "te_ecw_is_communist = no", "te_ecw_in_moscows_camp = no"):
            self.assertIn(line, month)

    def test_no_wall_around_a_city_the_west_has_left(self):
        self.assertIn("te_ecw_berlin_result value = 2", self.option("te_thaw46.21.c"))
        self.assertIn("global_var:te_ecw_berlin_result ?= 2", self.body("te_thaw46_berlin_is_open"))


if __name__ == "__main__":
    unittest.main()
