"""A Nuclear Disarmament treaty destroys the warheads over time (#286)."""
import math
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def read(path):
    text = (ROOT / path).read_text(encoding="utf-8-sig")
    return re.sub(r"#[^\n]*", "", text)


def block(text, name):
    start = re.search(rf"(?m)^\s*{re.escape(name)} = \{{", text)
    depth = 0
    for i in range(start.end() - 1, len(text)):
        depth += {"{": 1, "}": -1}.get(text[i], 0)
        if depth == 0:
            return text[start.start():i + 1]
    raise AssertionError(name)


def schedule(stock):
    """nd_taboo_dismantle_months_value's months, then nd_treaty_disarm_this_month_value each month."""
    left = min(math.floor(max(stock - 20, 0) / 10) + 12, 36)
    months = 0
    while stock > 0 and left > 0:
        stock -= min(math.ceil(stock / left), stock)
        left -= 1
        months += 1
    return months, stock


class TreatyDisarm(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.article = block(read("common/treaty_articles/extra_treaty_articles.txt"), "nuclear_disarmament")
        cls.effects = read("common/scripted_effects/nuclear_deterrence_effects.txt")
        cls.step = block(cls.effects, "nd_treaty_disarm_step")

    def test_the_treaty_starts_the_schedule_and_zeroes_no_arsenal(self):
        entry = block(self.article, "on_entry_into_force")
        self.assertIn("nd_treaty_disarm_begin = yes", entry)
        self.assertNotIn("name = nuclear_weapon_stockpile value = 0", entry)
        self.assertLess(entry.index("nd_taboo_note_renunciation"), entry.index("nd_treaty_disarm_begin"))
        begin = block(self.effects, "nd_treaty_disarm_begin")
        self.assertIn("name = nd_treaty_disarm_left value = nd_taboo_dismantle_months_value", begin)
        # A voluntary dismantling under way would retire the same warheads twice.
        self.assertIn("remove_variable = nd_dismantle_months_left", begin)

    def test_the_weekly_cleanup_leaves_the_schedule_its_warheads(self):
        pulse = read("common/journal_entries/je_nuclear_program.txt")
        after = pulse[pulse.index("modifier:country_nuclear_disarmament_bool = yes"):]
        head = after[:after.index("name = nuclear_weapon_stockpile")]
        self.assertIn("NOT = { has_variable = nd_treaty_disarm_left }", head)

    def test_no_warhead_counts_while_the_treaty_stands(self):
        armed = block(read("common/scripted_triggers/nuclear_deterrence_triggers.txt"), "nd_is_armed")
        self.assertIn("NOT = { modifier:country_nuclear_disarmament_bool = yes }", armed)
        self.assertIn("country_nuclear_disarmament_bool = yes", block(self.article, "source_modifier"))

    def test_a_treaty_gone_early_stops_it_before_anything_is_destroyed(self):
        gone = self.step.index("NOT = { modifier:country_nuclear_disarmament_bool = yes }")
        self.assertLess(gone, self.step.index("subtract = var:nd_treaty_disarm_now"))
        self.assertIn("nd_treaty_disarm_step = yes", block(self.effects, "nd_country_monthly_cleanup"))

    def test_every_arsenal_is_gone_within_the_schedule(self):
        for stock in (1, 2, 11, 12, 13, 25, 60, 147, 400, 2000):
            months, left = schedule(stock)
            self.assertEqual(left, 0, stock)
            self.assertLessEqual(months, 36, stock)

    def test_breaking_it_is_the_disarming_countrys_record(self):
        broken = block(self.article, "on_break")
        self.assertIn("scope:withdrawing_country = scope:article.source_country", broken)
        self.assertIn("RECORD = nuclear", broken)
        # Each article charges its own infamy; the engine adds none.
        self.assertIn("change_infamy", broken)
        self.assertIn("scope:treaty_options.remaining_binding_period", broken)

    def test_what_is_left_goes_back_into_service(self):
        """The treaty gone, the step only ends the count, and the entry gives Nuclear Power back."""
        stop = self.step[:self.step.index("nd_treaty_disarm_now")]
        self.assertNotIn("name = nuclear_weapon_stockpile", stop)
        pulse = read("common/journal_entries/je_nuclear_program.txt")
        self.assertRegex(pulse, r"var:nuclear_weapon_stockpile >= 1\s+NOT = \{ has_modifier = nuclear_power \}\s+"
                                r"\}\s+add_modifier = \{ name = nuclear_power \}")


if __name__ == "__main__":
    unittest.main()
