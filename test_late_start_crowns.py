"""companions/late_start_1946: Hungary's republic and the votes on the kings of Italy and Greece (te_crown46)."""
import re
import unittest

import test_late_start_1946 as shared

MOD = shared.MOD


def read(name: str) -> str:
    return re.sub(r"#.*", "", (MOD / name).read_text(encoding="utf-8-sig"))


class CrownsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.effects = read("common/scripted_effects/te_crown46_effects.txt")
        cls.events = read("events/te_crown46_events.txt")
        cls.pulse = read("common/on_actions/zz_te_crown46_on_actions.txt")
        cls.loc = (MOD / "localization/english/te_crown46_l_english.yml").read_text(encoding="utf-8-sig")

    def test_everyone_named_has_a_template(self):
        known = set()
        for path in (MOD / "common/character_templates").glob("*.txt"):
            known |= set(re.findall(r"^(\w+) = \{", path.read_text(encoding="utf-8-sig"), re.M))
        text = self.effects + read("common/scripted_triggers/te_crown46_triggers.txt")
        named = set(re.findall(r"(?:has_template|template|WHO|KING|BROTHER) = (\w+)", text))
        self.assertGreater(len(named), 6)
        self.assertEqual(set(), named - known)

    def test_the_odds_in_the_tooltips_are_the_weights(self):
        def chances(effect: str, answer: int) -> int:
            body = self.effects.split(f"{effect} = {{")[1].split("\n}")[0]
            weights = []
            for weight, entry in re.findall(r"\n\t\t(\d+) = \{(.*?)\n\t\t\}", body, re.S):
                changes = re.findall(rf"\?= {answer} \}}\s*add = (-?\d+)", entry)
                weights.append(int(weight) + sum(map(int, changes)))
            self.assertEqual(100, sum(weights))
            return weights[0]
        said = {"about 19 times in 20": 95, "about nine times in ten": 90, "about seven times in ten": 70,
                "about six times in ten": 60, "about 45 times in a hundred": 45}
        for key, effect, answer in (("italy_vote_1", "te_crown46_italy_counts", 1), ("italy_vote_2", "te_crown46_italy_counts", 2),
                                    ("italy_vote_3", "te_crown46_italy_counts", 3), ("greek_vote_1", "te_crown46_greece_counts", 1),
                                    ("greek_vote_2", "te_crown46_greece_counts", 2), ("hungary_asks", "te_crown46_hungary_counts", 0)):
            [text] = re.findall(rf' te_crown46_tt_{key}:0 "(.*)"', self.loc)
            self.assertEqual([chances(effect, answer)], [n for words, n in said.items() if words in text], key)

    def test_every_event_is_sent_and_every_answer_waits_for_its_count(self):
        sent = set(re.findall(r"id = (te_crown46\.\d+)", self.effects + self.events + self.pulse))
        self.assertEqual(set(re.findall(r"^(te_crown46\.\d+) = \{", self.events, re.M)), sent)
        for name in ("te_crown46_hungary_asks", "te_crown46_italy_vote", "te_crown46_greek_vote", "te_crown46_greece_waits"):
            self.assertIn(name, self.events)
            self.assertIn(f"has_global_variable = {name}", self.pulse)

    def test_each_answer_in_greece_counts_for_the_war(self):
        front = read("common/script_values/te_ecw_values.txt")
        for flag in ("te_crown46_greeks_trust", "te_crown46_greeks_freed"):
            self.assertEqual(1, self.events.count(f"set_global_variable = {flag}"), flag)
            self.assertEqual(1, front.count(f"has_global_variable = {flag}"), flag)

    def test_a_social_monarchy_is_no_republic(self):
        for name in ("common/scripted_effects/te_late_start_titles.txt", "common/scripted_triggers/te_late_start_titles.txt"):
            self.assertNotIn("has_law = law_type:law_monarchy", read(name))

    def test_hungarys_president_is_called_one(self):
        titles = read("common/scripted_triggers/te_late_start_titles.txt")
        self.assertIn("c:HUN ?= this", titles.split("te_late_start_led_by_president = {")[1].split("\n}")[0])


if __name__ == "__main__":
    unittest.main()
