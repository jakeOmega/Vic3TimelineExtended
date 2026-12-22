"""The AI's construction target in ai_strategy_default (#1771).

`wanted_construction_output` is what the engine's construction planning aims at. The mod INJECTs it: 0 in a market
game, where script buys an AI's construction, and vanilla's formula in a direct game, where the Construction Site is
the Construction Sector. An injected script value replaces the entity's own (scripting_best_practices.md), so the
block restates vanilla's whole field but for its first branch, the base game's free construction, which a direct
game replaces with a flat 10.

Run: python3 -m pytest test_ai_construction_target.py
"""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
STRATEGY = ROOT / "common/ai_strategies/edited_default_strategy.txt"
MODIFIERS = ROOT / "common/static_modifiers/te_construction_market_modifiers.txt"
FIELD = "wanted_construction_output"
MARKET = "if = { limit = { te_free_market_construction_on = yes } multiply = 0 }"


def field(path):
    """The field's body, comments and layout removed."""
    text = "\n".join(line.split("#", 1)[0] for line in path.read_text(encoding="utf-8-sig").splitlines())
    start = text.index("{", re.search(r"(?m)^\t%s\s*=" % FIELD, text).start()) + 1
    depth, end = 1, start
    while depth:
        depth += {"{": 1, "}": -1}.get(text[end], 0)
        end += 1
    return " ".join(text[start:end - 1].split())


def vanilla_path():
    try:
        from path_constants import base_game_path
    except Exception:
        return None
    path = Path(base_game_path) / "game/common/ai_strategies/00_default_strategy.txt"
    return path if path.is_file() else None


class Target(unittest.TestCase):
    def setUp(self):
        self.body = field(STRATEGY)

    def test_a_market_game_has_no_target(self):
        # Last, so nothing is added after it.
        self.assertTrue(self.body.endswith("min = 0 " + MARKET), self.body[-120:])
        self.assertEqual(self.body.count("te_free_market_construction_on"), 1)

    def test_a_direct_game_starts_from_its_flat_base(self):
        # Set, not added: the block must not depend on what vanilla's field held.
        base = re.search(r"te_direct_construction_base_modifier\s*=\s*\{[^}]*country_construction_add\s*=\s*(\d+)",
                         MODIFIERS.read_text(encoding="utf-8-sig")).group(1)
        self.assertTrue(self.body.startswith("value = %s add = { value = investment_pool_income" % base))

    def test_no_read_of_a_setting_the_mod_drops(self):
        self.assertNotIn("has_game_rule", self.body)

    @unittest.skipUnless(vanilla_path(), "no Victoria 3 install")
    def test_the_rest_is_vanillas(self):
        vanilla = field(vanilla_path())
        tail = "add = { value = investment_pool_income"
        ours = self.body[self.body.index(tail):self.body.index(" " + MARKET)]
        self.assertEqual(ours, vanilla[vanilla.index(tail):])


if __name__ == "__main__":
    unittest.main()
