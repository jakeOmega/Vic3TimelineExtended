"""Canada's independence in the 1946 start (companions/late_start_1946, te_ls_canada): it sells across the border, gets its pact and is told."""
import re
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent
MOD = REPO / "companions" / "late_start_1946"


def read(path: Path) -> str:
    return re.sub(r"#.*", "", path.read_text(encoding="utf-8-sig"))


def blocks(text: str) -> dict[str, str]:
    return {m[1]: m[0] for m in re.finditer(r"^([\w.]+) = \{\n.*?^\}", text, re.M | re.S)}


class CanadaTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        files = [read(p) for p in sorted((MOD / "common").glob("*/*te_ls_canada*.txt"))]
        cls.events = blocks(read(MOD / "events" / "te_ls_canada_events.txt"))
        cls.effects = blocks(read(MOD / "common/scripted_effects/te_ls_canada.txt"))
        cls.script = "\n".join([*files, *cls.events.values()])
        loc = (MOD / "localization/english/te_ls_canada_l_english.yml").read_text(encoding="utf-8-sig")
        cls.loc = dict(re.findall(r'^ ([\w.]+):0 "(.*)"$', loc, re.M))
        cls.loc_lines = len(loc.strip().split("\n")) - 1

    def test_every_event_is_sent(self):
        self.assertEqual(set(self.events), set(re.findall(r"\b(?:id|EVENT) = (te_ls_canada\.\d+)", self.script)))

    def test_every_text_exists_and_is_used(self):
        self.assertEqual(self.loc_lines, len(self.loc), "a line of the file is no entry, or a key is there twice")
        wanted = set(re.findall(r"\b(?:title|desc|flavor|custom_tooltip|name|text|NAME) = (te_ls_canada[\w.]*)", self.script))
        wanted -= set(re.findall(r"_variable = \{\s+name = (\w+)", self.script))
        self.assertEqual(wanted | {"te_ls_canada_sells_south_desc"}, set(self.loc))

    def test_canada_sells_south_from_the_first_week(self):
        """Its oil has no buyer outside Britain's market. Overseas a goods treaty needs thousands of ships, so it goes by land."""
        self.assertIn("trigger_event = { id = te_ls_canada.8 days = 7 }", self.effects["te_ls_canada_free"])
        self.assertIn("te_ls_contract = { GOOD = oil WITH = USA ", self.effects["te_ls_canada_sell_south"])
        sell = blocks(read(MOD / "common/scripted_effects/te_ls_contracts.txt"))["te_ls_contract"]
        self.assertIn("market_export_cap", sell)
        self.assertIn("market_import_cap", sell)
        self.assertLess(sell.index("withdraw = "), sell.index("create_treaty = "))
        self.assertIn("te_ls_can_sell_across = { WITH = USA }", self.effects["te_ls_canada_sell_south"])
        self.assertEqual(1, self.script.count("make_independent = yes"))

    def test_the_promised_trade_centers_are_the_ones_it_gets(self):
        """The tooltips and the guide give the number."""
        levels = [int(n) for n in re.findall(r"te_ls_canada_trade_center = \{ STATE = \w+ LEVELS = (\d+) \}", self.effects["te_ls_canada_free"])]
        for key in ("te_ls_canada_trade_centers_tt", "te_ls_canada_asks_with_pact_tt", "te_ls_canada_asks_without_pact_tt"):
            self.assertIn(f"{sum(levels)} levels", self.loc[key])
        self.assertIn(f"opens {sum(levels)}", read(MOD / "docs/player_guide.md"))

    def test_the_pact_waits_until_canada_is_no_subject(self):
        """A defensive pact between an overlord and its subject is void."""
        self.assertNotIn("create_treaty", self.effects["te_ls_canada_free"])
        self.assertRegex(self.effects["te_ls_canada_free"], r"id = te_ls_canada\.5 days = [1-9]")
        self.assertIn("is_subject = no", self.effects["te_ls_canada_treaty"])
        self.assertIn("global_var:te_ls_canada_wants ?= 1", self.effects["te_ls_canada_treaty"])

    def test_canada_hears_every_answer(self):
        """The events that tell it have no trigger: one that is false on the day would be dropped."""
        answers = re.findall(r"\n\toption = \{\n(.*?)\n\t\}", self.events["te_ls_canada.2"], re.S)
        self.assertEqual(["1", "2", "3"], [re.search(r"te_ls_canada_tell = \{ ANSWER = (\d)", a)[1] for a in answers])
        for name in ("te_ls_canada.3", "te_ls_canada.4"):
            self.assertNotIn("\n\ttrigger = {", self.events[name])

    def test_every_question_can_be_answered(self):
        for number in range(1, 5):
            event = self.events[f"te_ls_canada.{number}"]
            options = re.findall(r"\n\toption = \{\n(.*?)\n\t\}", event, re.S)
            self.assertGreaterEqual(len([o for o in options if "\t\ttrigger = {\n" not in o and not o.count("\n\t\ttrigger = ")]), 2)
            self.assertEqual(len(options), event.count("ai_chance = {"))
            self.assertEqual(1, event.count("default_option = yes"))


if __name__ == "__main__":
    unittest.main()
