"""Private Actors, Involvement's bounds (issue #2171 and its second review; docs/systems/mod_systems/private_actors.md
§ Abroad, "Its bounds", and § Pulled Abroad).

The engine asserts when an add_involvement leaves an interest outside 0 to 10,000. Script reads only the tier, so the
take-back of what a concession added (te_pa_pr_take_back) is held to te_pa_inv_home_floor, the least Involvement the
home can hold at its tier. The engine keeps a tier that has just risen for INTEREST_TIER_REDUCTION_GRACE_PERIOD_DAYS
before it may fall, and over those days the score decays by INTEREST_DECAY_SPEED a week, below the tier's bottom: so the
floor is the tier's bottom less the most those days' weekly steps can take (te_pa_inv_grace_drop: 30 days hold five
steps of 20 where the tier rose between two), never below 0.

The scenario the second review found, worked here: a home with no other presence in the region; its concession at
strength 100 adds 125, which lifts it from None to Observant (100); three weeks later, in the same month (so the tally's
monthly fade has taken nothing), the home forbids the concession and the firm complies. The tally is 125, the score 65.
Held to Observant's bottom, 100 was taken: 65 - 100 is below 0, the assertion. Held to the bottom less the grace's
decay, nothing is taken at Observant.

Run: .venv/bin/python -m pytest test_pa_involvement_bounds.py -q
"""

import re
import unittest
from fractions import Fraction
from pathlib import Path

from vanilla_parsed import vanilla_define

ROOT = Path(__file__).resolve().parent
ABROAD_VALUES = "common/script_values/te_pa_abroad_values.txt"
PROTECT_EFFECTS = "common/scripted_effects/te_pa_protect_effects.txt"

# The tiers' bottoms (vanilla 1.15.2's common/interest_tier_types: None 0, Observant 100, Engaged 1,000, Influential
# 2,500, Pervasive 5,000, Hegemonic 9,000), as te_pa_inv_tier_floor writes them.
TIER_FLOORS = {0: 0, 1: 100, 2: 1000, 3: 2500, 4: 5000, 5: 9000}


def text(rel) -> str:
    return (ROOT / rel).read_text(encoding="utf-8-sig")


def block(rel: str, name: str) -> str:
    body = text(rel)
    start = body.index(f"\n{name} = {{")
    end = body.index("\n}", start)
    return body[start:end]


def words(body: str) -> str:
    return " ".join(" ".join(line.split("#", 1)[0] for line in body.splitlines()).split())


def number(name: str) -> Fraction:
    match = re.search(rf"^{name} = (-?[\d.]+)\s*$", text(ABROAD_VALUES), re.M)
    return Fraction(match.group(1))


def floor_new(tier: int) -> Fraction:
    return max(Fraction(0), TIER_FLOORS[tier] - number("te_pa_inv_grace_drop"))


class TheScriptTest(unittest.TestCase):

    def test_the_decay_is_vanillas(self):
        self.assertEqual(number("te_pa_inv_fade_week"), Fraction(vanilla_define("NDiplomacy", "INTEREST_DECAY_SPEED")))
        self.assertEqual(number("te_pa_inv_max"), Fraction(vanilla_define("NDiplomacy", "INTEREST_MAX_INVOLVEMENT")))

    def test_the_tier_floors(self):
        body = words(block(ABROAD_VALUES, "te_pa_inv_tier_floor"))
        for tier, floor in TIER_FLOORS.items():
            if tier:
                with self.subTest(tier=tier):
                    self.assertIn(f"te_pa_inv_tier >= {tier} }} value = {floor} }}", body)

    def test_the_grace_drop_is_the_most_the_grace_can_take(self):
        grace = int(vanilla_define("NDiplomacy", "INTEREST_TIER_REDUCTION_GRACE_PERIOD_DAYS"))
        decay = Fraction(vanilla_define("NDiplomacy", "INTEREST_DECAY_SPEED"))
        # a window of 30 days holds at most ceil(30 / 7) = 5 weekly steps
        self.assertEqual(number("te_pa_inv_grace_drop"), decay * -(-grace // 7))

    def test_the_home_floor_is_the_tiers_bottom_less_the_graces_decay(self):
        body = words(block(ABROAD_VALUES, "te_pa_inv_home_floor"))
        self.assertEqual(body, "te_pa_inv_home_floor = { value = 0 scope:te_pa_home ?= { add = te_pa_inv_tier_floor } "
                               "subtract = te_pa_inv_grace_drop min = 0")
        take = words(block(PROTECT_EFFECTS, "te_pa_pr_take_back"))
        self.assertIn("set_variable = { name = te_pa_pr_inv_back value = { value = te_pa_pr_inv_left_$N$ "
                      "max = te_pa_inv_home_floor } }", take)

    def test_fix_inv_take_arms_only_on_a_reading_that_shows_something(self):
        body = words(block(PROTECT_EFFECTS, "te_pa_debug_fix_inv_take"))
        self.assertIn("limit = { NOT = { has_global_variable = te_pa_sc_fix_inv_take_done } "
                      "OR = { te_pa_pr_inv_left_$N$ > 0 te_pa_inv_home_tier >= 1 } }", body)


class WorkedTest(unittest.TestCase):
    """The arithmetic, with the script's numbers and vanilla's defines."""

    GRACE_DAYS = int(vanilla_define("NDiplomacy", "INTEREST_TIER_REDUCTION_GRACE_PERIOD_DAYS"))
    DECAY_WEEK = Fraction(vanilla_define("NDiplomacy", "INTEREST_DECAY_SPEED"))

    def test_the_reviews_scenario(self):
        add = 125                              # a concession at strength 100 (te_pa_cn_inv_per_str 1.25)
        score = Fraction(add)                  # a home with no other presence in the region: target 0
        tier = 1                               # 125 lifts it to Observant, kept 30 days
        weeks = 3
        score -= self.DECAY_WEEK * weeks       # 65 three weeks on, still Observant
        left = Fraction(add)                   # same month: the monthly fade has taken nothing
        old_take = min(left, TIER_FLOORS[tier])
        new_take = min(left, floor_new(tier))
        self.assertEqual(score, 65)
        self.assertEqual(old_take, 100)
        self.assertLess(score - old_take, 0)
        self.assertGreaterEqual(score - new_take, 0)
        self.assertEqual(new_take, 0)
        # two weeks later, in the next month, the fade (te_pa_cn_inv_fade, about 86.7 a month) leaves 38 of the 125
        # against a score of 25: still Observant, still nothing taken
        self.assertEqual(min(left - Fraction(20 * 52, 12), floor_new(tier)), 0)

    def test_no_take_back_passes_zero_inside_the_grace(self):
        # the tier rose at some hour between two weekly steps; over the grace the score loses a step at each one
        for offset in range(1, 8):                   # days from the rise to the first step
            for days in range(self.GRACE_DAYS + 1):
                steps = 0 if days < offset else 1 + (days - offset) // 7
                for tier in TIER_FLOORS:
                    least = max(Fraction(0), TIER_FLOORS[tier] - self.DECAY_WEEK * steps)
                    with self.subTest(offset=offset, days=days, tier=tier):
                        # whatever the tally, what is taken is at most the floor, which the score is at or above
                        self.assertLessEqual(floor_new(tier), least)

    def test_none_and_the_tiers_above(self):
        self.assertEqual([floor_new(tier) for tier in TIER_FLOORS], [0, 0, 900, 2400, 4900, 8900])


if __name__ == "__main__":
    unittest.main()
