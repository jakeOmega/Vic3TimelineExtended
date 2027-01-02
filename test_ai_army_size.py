"""The AI's wanted army size: vanilla's whole script value, then the mod's cap.

common/script_values/zz_te_ai_army_size.txt restates vanilla's
wanted_army_size_script_value and caps it at a Forced Disarmament limit. When an
INJECT held the cap alone, AI countries let their armies go (2026-12-23), so the
copy has to be a bare definition that sorts after vanilla's file, and has to be
vanilla's in full.

Vanilla is read from the committed vanilla_parsed/ snapshot. After a vanilla
patch changes the value, restate the new one from the game's
common/script_values/ai_script_values.txt, keeping the cap last.

Run: python3 -m unittest test_ai_army_size -v
"""

import json
import re
import unittest
from pathlib import Path

from paradox_file_parser import ParadoxFileParser

ROOT = Path(__file__).resolve().parent
SCRIPT_VALUES = ROOT / "common/script_values"
OURS = SCRIPT_VALUES / "zz_te_ai_army_size.txt"
NAME = "wanted_army_size_script_value"
MEANS = ["=", {
    "limit": ["=", {"has_variable": ["=", "te_ai_army_means"], "is_at_war": ["=", "no"]}],
    "max": ["=", "te_ai_army_means_wish"],
}]
FLOOR = ["=", {
    "limit": ["=", {"has_variable": ["=", "te_ai_army_floor"]}],
    "min": ["=", "var:te_ai_army_floor"],
}]
HOLD = ["=", {
    "limit": ["=", {"has_variable": ["=", "te_ai_army_hold"], "is_at_war": ["=", "yes"]}],
    "min": ["=", "te_ai_army_hold_wish"],
}]
CEILING = ["=", {
    "limit": ["=", {"has_variable": ["=", "te_ai_army_ceiling"]}],
    "max": ["=", "var:te_ai_army_ceiling"],
}]
CAP = ["=", {
    "limit": ["=", {"has_variable": ["=", "te_ta_army_limit"]}],
    "max": ["=", "var:te_ta_army_limit"],
}]


def ours():
    parser = ParadoxFileParser()
    parser.parse_file(str(OURS), apply_directives=False)
    return json.loads(json.dumps(parser.data))


class AiArmySizeTest(unittest.TestCase):
    def test_the_copy_is_vanillas_with_the_floor_the_ceiling_and_the_cap_added(self):
        value = ours()[NAME]
        self.assertEqual(value[1]["if"].pop(), CAP, "the cap is the last `if`")
        self.assertEqual(value[1]["if"].pop(), CEILING, "a script's own ceiling comes before it")
        self.assertEqual(value[1]["if"].pop(), HOLD, "an invaded country's barracks before that")
        self.assertEqual(value[1]["if"].pop(), FLOOR, "and a script's own floor before that")
        self.assertEqual(value[1]["if"].pop(), MEANS, "what a country short of money can pay for comes first")
        vanilla = json.loads((ROOT / "vanilla_parsed/common/script_values.json").read_text(encoding="utf-8"))
        self.assertEqual(value, vanilla[NAME], "vanilla's value changed: restate it")

    def test_the_cap_is_the_last_step(self):
        text = re.sub(r"\s+", " ", OURS.read_text(encoding="utf-8-sig"))
        self.assertTrue(text.rstrip().endswith(
            "if = { limit = { has_variable = te_ta_army_limit } max = var:te_ta_army_limit } }"))

    def test_the_copy_is_read_after_vanillas(self):
        files = json.loads((ROOT / "vanilla_parsed/common_files.json").read_text(encoding="utf-8"))
        self.assertIn("ai_script_values.txt", json.dumps(files))
        self.assertGreater(OURS.name, "ai_script_values.txt")

    def test_nothing_else_defines_or_injects_it(self):
        holders = [p.name for p in SCRIPT_VALUES.glob("*.txt")
                   if re.search(rf"^(?:\w+:)?{NAME}\s*=", p.read_text(encoding="utf-8-sig"), re.M)]
        self.assertEqual(holders, [OURS.name])



class InvadedArmyTest(unittest.TestCase):
    """An AI fighting on its own soil keeps its barracks (docs/systems/mod_systems/ai.md, "An Invaded AI's Army")."""

    def setUp(self):
        self.ai = json.loads((ROOT / "vanilla_parsed/defines.json").read_text(encoding="utf-8"))["NAI"]
        self.values = (SCRIPT_VALUES / "te_ai_army_hold_values.txt").read_text(encoding="utf-8-sig")
        self.hooks = (ROOT / "common/on_actions/te_ai_army_hold_on_actions.txt").read_text(encoding="utf-8-sig")

    def block(self, text, name):
        return re.search(rf"(?ms)^{name} = \{{\n(.*?)^\}}", text)[1]

    def multiplier(self, name):
        return float(re.search(r"multiply = ([\d.]+)", self.block(self.values, name))[1])

    def test_half_the_wish_is_the_barracks_it_keeps(self):
        half = float(self.ai["MONEY_SPENDING_MILITARY_CRITICAL_THRESHOLD"])
        self.assertGreaterEqual(half * self.multiplier("te_ai_army_hold_wish"), 1)

    def test_the_doubled_wish_covers_every_cut_and_no_building(self):
        # a surplus s of income is an income of 1 / (1 - s) times expenses
        line = 1 / (1 - self.multiplier("te_ai_army_tight_line"))
        self.assertGreater(line, float(self.ai["MONEY_SPENDING_MAX_RATIO_TO_REMOVE_SHOULD_HAVE"]))
        self.assertLess(line, float(self.ai["MONEY_SPENDING_MIN_RATIO_TO_ADD_SHOULD_HAVE"]))

    def test_bankruptcy_ends_it_until_peace(self):
        default = self.block(self.hooks, "te_ai_army_hold_default")
        self.assertIn("remove_variable = te_ai_army_hold\n", default)
        self.assertIn("set_variable = te_ai_army_hold_lapsed", default)
        monthly = self.block(self.hooks, "te_ai_army_hold_monthly")
        begins = monthly[monthly.rindex("else_if"):]
        for gate in ("is_ai = yes", "in_default = no", "NOT = { has_variable = te_ai_army_hold_lapsed }", "te_ai_army_on_soil = yes"):
            self.assertIn(gate, begins)

    def test_whoever_started_the_war_gets_nothing(self):
        triggers = (ROOT / "common/scripted_triggers/te_modern_war_triggers.txt").read_text(encoding="utf-8-sig")
        self.assertIn("\t\tte_mw_did_not_start = yes\n\t\tOR = {", self.block(triggers, "te_ai_army_on_soil"))
        self.assertIn("\tte_mw_did_not_start = yes\n", self.block(triggers, "te_mw_defends_home"))


if __name__ == "__main__":
    unittest.main()
