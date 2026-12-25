"""The switches a companion mod with another start date sets (te_start_date_triggers.txt) change nothing in this mod's own
start, and can_form_power_bloc holds the AI alone to its one.
"""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def block(path, name):
    text = re.sub(r"#.*", "", (ROOT / path).read_text(encoding="utf-8-sig"))
    match = re.search(rf"^{name} = \{{\n(.*?)^\}}", text, re.S | re.M)
    assert match, name
    return " ".join(match[1].split())


class PowerBlocFounding(unittest.TestCase):
    def test_the_ai_may_found_blocs_from_the_start(self):
        body = block("common/scripted_triggers/te_start_date_triggers.txt", "te_ai_may_found_power_blocs")
        self.assertEqual(body, "always = yes")

    def test_the_rule_asks_the_switch_of_the_ai_alone(self):
        body = block("common/scripted_rules/00_scripted_rules.txt", "can_form_power_bloc")
        self.assertEqual(body, "country_can_form_power_bloc = yes "
                               "trigger_if = { limit = { is_ai = yes } te_ai_may_found_power_blocs = yes }")


if __name__ == "__main__":
    unittest.main()
