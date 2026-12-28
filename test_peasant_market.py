"""Peasants under Collectivized Agriculture buy more on the market (docs/systems/mod_systems/pops_and_migration.md,
"What Collectivized Peasants Buy"), and the 1946 start's economy tool counts on the same share."""

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LAW = ROOT / "common" / "laws" / "te_peasant_market_law_injections.txt"
TOOL = ROOT / "companions" / "late_start_1946" / "tools" / "build_economy.py"


def _constant(name: str) -> float:
    return float(re.search(rf"^{name} = ([\d.]+)", TOOL.read_text(encoding="utf-8"), re.M).group(1))


class PeasantMarketTests(unittest.TestCase):
    def setUp(self):
        pops = json.loads((ROOT / "vanilla_parsed" / "common" / "pop_types.json").read_text(encoding="utf-8"))
        self.base = float(pops["peasants"][1]["consumption_mult"][1])
        text = LAW.read_text(encoding="utf-8-sig")
        self.added = float(re.search(r"INJECT:law_collectivized_agriculture = \{\s*modifier = \{\s*"
                                     r"state_peasants_consumption_multiplier_add = ([\d.]+)", text).group(1))

    def test_the_1946_tool_has_the_games_shares(self):
        self.assertAlmostEqual(_constant("PEASANT_SPENDING"), self.base)
        self.assertAlmostEqual(_constant("COLLECTIVE_SPENDING"), self.base + self.added)

    def test_the_modifier_exists(self):
        types = json.loads((ROOT / "vanilla_parsed" / "common" / "modifier_types.json").read_text(encoding="utf-8"))
        self.assertIn("state_peasants_consumption_multiplier_add", types)


if __name__ == "__main__":
    unittest.main()
