"""Hired Carriers, the Trade Center method without ships (transport_goods.md): it takes no Merchant Marine, trades the
least per level, and the AI is moved onto it only where its market sells none."""
from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
NAME = "pm_trade_center_trade_quantity_hired_carriers"


def text(path: str) -> str:
    return re.sub(r"#.*", "", (ROOT / path).read_text(encoding="utf-8-sig"))


def block(source: str, name: str) -> str:
    match = re.search(rf"^{re.escape(name)} = \{{\n(.*?)^\}}", source, re.S | re.M)
    assert match, name
    return match.group(1)


def group() -> list[str]:
    body = block(text("common/production_method_groups/extra_pm_groups.txt"), "REPLACE:pmg_trade_quantity_trade_center")
    return re.findall(r"\bpm_\w+", body)


class HiredCarriersTest(unittest.TestCase):
    def test_no_goods_and_no_staff_of_its_own(self):
        body = block(text("common/production_methods/extra_pms.txt"), NAME)
        self.assertNotIn("goods_input", body)
        self.assertNotIn("building_employment", body)
        self.assertNotIn("unlocking", body)

    def test_it_trades_the_least(self):
        mine = block(text("common/production_methods/extra_pms.txt"), NAME)
        quantity = float(re.search(r"state_trade_quantity_mult = (-[0-9.]+)", mine).group(1))
        vanilla = json.loads((ROOT / "vanilla_parsed/common/pms.json").read_text(encoding="utf-8"))
        smallest = vanilla["pm_trade_center_trade_quantity_limited"][1]["state_modifiers"][1]["unscaled"][1]
        self.assertLess(quantity, float(smallest["state_trade_quantity_mult"][1]))
        self.assertGreater(quantity, -1)

    def test_the_group_keeps_every_vanilla_method(self):
        vanilla = json.loads((ROOT / "vanilla_parsed/common/pm_groups.json").read_text(encoding="utf-8"))
        theirs = vanilla["pmg_trade_quantity_trade_center"][1]["production_methods"][1]
        methods = group()
        self.assertEqual(methods[0], NAME)
        self.assertEqual(methods[1:1 + len(theirs)], theirs)
        self.assertEqual(len(methods), len(set(methods)))

    def test_the_ai_moves_only_without_ships(self):
        hook = text("common/on_actions/te_trade_center_on_actions.txt")
        yearly = block(hook, "te_tc_hired_carriers_yearly")
        self.assertIn("is_ai = yes", yearly)
        move = yearly.index(f"PM = {NAME}")
        self.assertIn("te_market_has_no_merchant_marine = yes", yearly[:move])
        self.assertLess(yearly.index("remove_variable = te_tc_hired"), move)

    def test_one_bad_year_does_not_move_a_center(self):
        yearly = block(text("common/on_actions/te_trade_center_on_actions.txt"), "te_tc_hired_carriers_yearly")
        move = yearly.index(f"PM = {NAME}")
        self.assertIn("occupancy < 0.25", yearly[:move])
        self.assertIn("limit = { has_variable = te_tc_empty_last_year }", yearly[:move])
        days = int(re.search(r"name = te_tc_empty_last_year days = (\d+)", yearly).group(1))
        self.assertTrue(365 < days < 730)


if __name__ == "__main__":
    unittest.main()
