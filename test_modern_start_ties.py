"""companions/modern_start_2026: the table of relations is sound and its game file is up to date."""
import json
import re
import unittest
from unittest import mock

import conftest  # noqa: F401  (stands in for the game's paths)
import test_modern_start_2026 as shared
from paradox_file_parser import ParadoxFileParser
from test_modern_start_2026 import MOD


class ModernStartTiesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with mock.patch.object(shared, "TOOLS", ("build_map", "build_ties")):
            cls.tool = shared.load_tools()["build_ties"]

    def test_table_has_no_problems_and_the_file_is_up_to_date(self):
        self.assertEqual([], self.tool.problems())
        self.assertEqual(self.tool.script(), self.tool.RELATIONS.read_text(encoding="utf-8-sig"), "run tools/build_ties.py")

    def test_embargo_files_are_up_to_date_and_every_embargo_has_a_source(self):
        for path, text in self.tool.outputs():
            self.assertEqual(text, path.read_text(encoding="utf-8-sig"), "run tools/build_ties.py")
        for row in self.tool.build_map.read_table(self.tool.EMBARGO_TABLE):
            self.assertRegex(row["source"], r"^https://", f"{row['maker']} on {row['target']}")

    def test_embargo_that_could_not_last_is_reported(self):
        for maker, target in (("FRA", "RUS"), ("USA", "GBR")):
            with mock.patch.object(self.tool, "embargoes", lambda pair=(maker, target): {pair[0]: [pair[1]]}):
                self.assertTrue(self.tool.embargo_problems(), f"{maker} on {target}")

    def test_embargo_action_is_the_games_own_but_for_the_four_conditions(self):
        parsed = ParadoxFileParser()
        parsed.parse_file(str(self.tool.EMBARGO_ACTION))
        ours = json.loads(json.dumps(parsed.data))["embargo"]
        self.assertIn("\nREPLACE:embargo = {\n", self.tool.embargo_action())
        stands = ["=", {"te_modern_start_embargo_stands": ["=", "yes"]}]
        self.assertEqual(stands, ours[1]["ai"][1]["will_break"][1].pop("NOT"))
        relevance, need = [need for _, need in ours[1]["pact"][1]["requirement_to_maintain"] if "embargo_stands" in json.dumps(need)]
        _, either = relevance["trigger"][1].pop("custom_tooltip")[1]["OR"]
        self.assertEqual(["=", "yes"], either.pop("te_modern_start_embargo_stands"))
        self.assertEqual(["has_diplomatic_relevance"], list(either))
        relevance["trigger"][1].update(either)
        self.assertEqual(stands, need["show_about_to_break_warning"][1].pop("NOT"))
        tooltip = need["trigger"][1]["custom_tooltip"][1]
        _, either = tooltip.pop("OR")
        self.assertEqual(["=", "yes"], either.pop("te_modern_start_embargo_stands"))
        tooltip.update(either)
        self.assertEqual(json.loads(self.tool.VANILLA_ACTIONS.read_text(encoding="utf-8"))["embargo"], ours)

    def test_ai_keeps_each_embargo_of_the_table(self):
        text = self.tool.EMBARGO_TRIGGER.read_text(encoding="utf-8-sig")
        kept = {}
        for maker, body in re.findall(r"c:(\w+) \?= this\n(.*?)^\t\t\}", text, re.M | re.S):
            kept[maker] = re.findall(r"c:(\w+) \?= scope:target_country", body)
        self.assertEqual(self.tool.embargoes(), kept)

    def test_no_treaty_ends_an_embargo_while_the_sanctions_last(self):
        # The two articles the game's own embargo and te_modern_start_embargo_keep give way to
        parsed = ParadoxFileParser()
        parsed.parse_file(str(MOD / "common" / "treaty_articles" / "zz_te_modern_start_treaty_articles.txt"))
        text = (MOD / "common" / "treaty_articles" / "zz_te_modern_start_treaty_articles.txt").read_text(encoding="utf-8-sig")
        self.assertEqual(["trade_privilege", "foreign_investment_rights"], re.findall(r"^INJECT:(\w+) = \{", text, re.M))
        for ours, other in (("source", "target"), ("target", "source")):
            check = rf"scope:{ours}_country = \{{\s+NOT = \{{ te_modern_start_sanctions_on = \{{ OTHER = scope:{other}_country \}} \}}"
            self.assertEqual(2, len(re.findall(check, text)))

    def test_every_embargo_an_ai_loses_is_put_back(self):
        text = self.tool.EMBARGO_CHECK.read_text(encoding="utf-8-sig")
        kept = re.findall(r"^\tte_modern_start_embargo_keep = \{ MAKER = (\w+) TARGET = (\w+) \}", text, re.M)
        self.assertEqual([(maker, target) for maker, targets in self.tool.embargoes().items() for target in targets], kept)
        month = (MOD / "common" / "on_actions" / "zz_te_modern_start_forces_on_actions.txt").read_text(encoding="utf-8-sig")
        self.assertLess(month.rindex("te_modern_start_embargoes_check = yes"), month.index("te_modern_start_embargoes_keep = yes"))

    def test_no_pair_is_set_twice(self):
        pairs = []
        for path in (MOD / "common" / "history" / "diplomacy").glob("*.txt"):
            for first, body in re.findall(r"^\tc:(\w+) \?= \{(.*?)^\t\}", path.read_text(encoding="utf-8-sig"), re.M | re.S):
                pairs += [frozenset((first, second)) for second in re.findall(r"set_relations = \{ country = c:(\w+)", body)]
        self.assertGreater(len(pairs), 600)
        self.assertEqual(len(pairs), len(set(pairs)))

    def test_allies_are_not_on_bad_terms(self):
        stands = {frozenset(pair): value for pair, value in self.tool.relations().items()}
        for path in (MOD / "common" / "history" / "treaties").glob("te_modern_start_treaties*.txt"):
            text = path.read_text(encoding="utf-8-sig")
            for a, b, body in re.findall(r"first_country = c:(\w+)\s+second_country = c:(\w+)(.*?)^\t\}", text, re.M | re.S):
                if "defensive_pact" in body:
                    self.assertGreaterEqual(stands.get(frozenset((a, b)), 0), 0, f"{a} and {b}")


if __name__ == "__main__":
    unittest.main()
