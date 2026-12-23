"""Every ship type the mod adds has a fallback name list of its own class.

A ship type in no list comes out unnamed, and the engine logs nothing. Ten of the
nineteen were missing until 2026-12-23.
"""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FALLBACKS = ROOT / "common/ship_name_definitions/99_extra_ship_name_definitions_fallbacks.txt"


def mod_ship_types() -> set[str]:
    types: set[str] = set()
    for path in (ROOT / "common/ship_types").glob("*.txt"):
        types |= set(re.findall(r"^(ship_type_\w+)\s*=", path.read_text(encoding="utf-8-sig"), re.M))
    return types


def name_lists() -> dict[str, set[str]]:
    text = FALLBACKS.read_text(encoding="utf-8-sig")
    blocks = re.findall(r"^(shipname_\w+) = \{(.*?)^\}", text, re.M | re.S)
    lists = {}
    for name, body in blocks:
        allowed = re.search(r"allowed_ship_types = \{(.*?)\}", body, re.S)
        assert allowed, name
        lists[name] = set(allowed.group(1).split())
    return lists


class ShipNameFallbacksTest(unittest.TestCase):
    def test_every_mod_ship_type_has_an_endless_fallback(self):
        ordinal = [types for name, types in name_lists().items() if "_ordinal_" in name]
        self.assertTrue(mod_ship_types())
        self.assertEqual(set().union(*ordinal), mod_ship_types())
        self.assertEqual(sum(map(len, ordinal)), len(mod_ship_types()), "a ship type is in two classes")

    def test_a_class_lists_the_same_ships_in_every_tier(self):
        lists = name_lists()
        for ship_class in ("capital_ships", "cruisers", "torpedo_craft"):
            ordinal = lists[f"shipname_fallback_ordinal_te_{ship_class}"]
            for tier in ("high", "medium", "low"):
                self.assertEqual(lists[f"shipname_fallback_te_{ship_class}_{tier}"], ordinal, (ship_class, tier))


if __name__ == "__main__":
    unittest.main()
