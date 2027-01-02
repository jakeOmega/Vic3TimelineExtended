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
            with mock.patch.object(self.tool, "embargoes", lambda *bases, pair=(maker, target): {pair[0]: [pair[1]]}):
                self.assertTrue(self.tool.embargo_problems(), f"{maker} on {target}")

    def test_sanctions_stand_as_in_the_main_mod_and_for_the_kept_embargoes(self):
        # The game keeps the first of two triggers with one name, and the action itself stays the main mod's
        self.assertLess(self.tool.EMBARGO_TRIGGER.name, self.tool.MAIN_TRIGGERS.name)
        self.assertEqual([], list((MOD / "common" / "diplomatic_actions").glob("*embargo*")))
        found = []
        for path in (self.tool.EMBARGO_TRIGGER, self.tool.MAIN_TRIGGERS):
            parsed = ParadoxFileParser()
            parsed.parse_file(str(path))
            found.append(json.loads(json.dumps(parsed.data))["te_sx_stands"])
        ours, main = found
        self.assertEqual(["=", "yes"], ours[1]["OR"][1].pop("te_modern_start_embargo_stands"))
        self.assertEqual(main, ours)

    def test_each_embargo_with_a_cause_is_laid_as_sanctions(self):
        text = self.tool.EMBARGO_CHECK.read_text(encoding="utf-8-sig")
        laid = re.findall(r"^\tc:(\w+) \?= \{ te_sx_lay = \{ ON = c:(\w+) \} \}", text, re.M)
        table = {(row["maker"], row["target"]): row["basis"] for row in self.tool.build_map.read_table(self.tool.EMBARGO_TABLE)}
        self.assertEqual(sorted(pair for pair, basis in table.items() if basis != "kept"), sorted(laid))
        self.assertLess(text.index("amendment_sanctions_act"), text.index("te_sx_lay"))
        history = (MOD / "common" / "history" / "extra_history.txt").read_text(encoding="utf-8-sig")
        self.assertIn("\tte_modern_start_sanctions_causes = yes\n", history)
        # Land counts only while its loser claims a state the taker holds
        states = (MOD / "common" / "history" / "states" / "te_modern_start_russia.txt").read_text(encoding="utf-8-sig")
        self.assertIn("add_claim = c:UKR", states)
        for target in (target for (_, target), basis in table.items() if basis == "land"):
            for loser in self.tool.TAKEN[target]:
                self.assertIn(f"\tc:{target} ?= {{ te_sx_took_from = {{ WHOM = c:{loser} }} }}\n", text)
        for attacker, victims in self.tool.ATTACKED.items():
            for victim in victims:
                self.assertIn(f"\tc:{attacker} ?= {{ te_sx_attacked = {{ WHOM = c:{victim} }} }}\n", text)

    def test_ai_keeps_each_embargo_without_a_cause(self):
        text = self.tool.EMBARGO_TRIGGER.read_text(encoding="utf-8-sig")
        kept = {}
        for maker, body in re.findall(r"c:(\w+) \?= this\n(.*?)^\t\t\}", text, re.M | re.S):
            kept[maker] = re.findall(r"c:(\w+) \?= scope:target_country", body)
        self.assertEqual(self.tool.embargoes("kept"), kept)

    def test_no_treaty_ends_an_embargo_while_the_sanctions_last(self):
        # The main mod's two articles ask te_sx_may_deal. It replaces both, so an INJECT of ours into them would be lost
        main = MOD.parent.parent / "common"
        articles = (main / "treaty_articles" / "134_ordinary_deals.txt").read_text(encoding="utf-8-sig")
        for name in ("trade_privilege", "foreign_investment_rights"):
            self.assertIn("te_sx_may_deal = yes", articles.split(f"\nREPLACE:{name} = {{")[1].split("\n}")[0])
        # Of two triggers of one name the game keeps the first it reads
        self.assertLess(self.tool.EMBARGO_TRIGGER.name, "te_sanctions_triggers.txt")
        body = self.tool.EMBARGO_TRIGGER.read_text(encoding="utf-8-sig").split("\nte_sx_may_deal = {\n")[1].split("\n}")[0]
        for ours, other in (("source", "target"), ("target", "source")):
            part = body.split(f"\tscope:{ours}_country = {{\n")[1].split("\n\t}")[0]
            self.assertIn(f"NOT = {{ te_sx_sanctions = {{ ON = scope:{other}_country }} }}", part)
            self.assertIn(f"NOT = {{ te_modern_start_sanctions_on = {{ OTHER = scope:{other}_country }} }}", part)

    def test_an_embargo_put_back_leaves_one_modifier_and_waits_for_peace(self):
        body = self.tool.EMBARGO_CHECK.read_text(encoding="utf-8-sig").split("\nte_modern_start_embargo_keep = {\n")[1]
        self.assertIn("NOT = { has_war_with = c:$TARGET$ }", body)
        self.assertLess(body.index("remove_modifier = te_modern_start_sanctions_upkeep"), body.index("add_modifier = { name = te_modern_start_sanctions_upkeep"))

    def test_every_embargo_without_a_cause_is_put_back(self):
        text = self.tool.EMBARGO_CHECK.read_text(encoding="utf-8-sig")
        kept = re.findall(r"^\tte_modern_start_embargo_keep = \{ MAKER = (\w+) TARGET = (\w+) \}", text, re.M)
        self.assertEqual([(maker, target) for maker, targets in self.tool.embargoes("kept").items() for target in targets], kept)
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
