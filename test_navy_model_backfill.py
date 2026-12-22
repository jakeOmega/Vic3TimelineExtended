"""A coastal country with no law in Navy Model gets the group's default (#2211).

Navy Model is the one vanilla law group with an `enable` gate, and a country made mid-game on a coast, or one that gains
a coast, can hold no law in it. The engine then floods error.log (political_movement.cpp:731) while the country enacts
one. te_navy_model_backfill mends that at each country's monthly pulse. These tests hold its list to the group's laws,
vanilla's and the mod's, so a law added later can't be overwritten by the backfill every month.
"""
import json
import re
import unittest
from pathlib import Path

from paradox_file_parser import ParadoxFileParser

ROOT = Path(__file__).resolve().parent
GROUP = "lawgroup_navy_model"


def _parse(path):
    parser = ParadoxFileParser()
    return parser.parse_object(parser.tokenize("{" + path.read_text(encoding="utf-8-sig") + "}"))[0]


def _block(path, name):
    text = (ROOT / path).read_text(encoding="utf-8-sig")
    return re.search(r"^%s = \{\n(.*?)^\}" % re.escape(name), text, re.S | re.M).group(1)


def _group_laws():
    laws = json.loads((ROOT / "vanilla_parsed" / "common" / "laws.json").read_text(encoding="utf-8"))
    for path in sorted((ROOT / "common" / "laws").glob("*.txt")):
        laws.update(_parse(path))
    return {name.split(":")[-1] for name, body in laws.items() if GROUP in str(body)}


class NavyModelBackfillTest(unittest.TestCase):
    def test_it_names_every_law_of_the_group(self):
        body = _block("common/scripted_effects/extra_effects.txt", "te_navy_model_backfill")
        named = set(re.findall(r"has_law = law_type:(\w+)", body))
        self.assertEqual(named, _group_laws())
        self.assertIn("law_merchant_navy", named)
        self.assertIn("any_scope_state = { is_coastal = yes }", body)
        self.assertEqual(re.findall(r"activate_law = law_type:(\w+)", body), ["law_merchant_navy"])

    def test_it_runs_at_each_countrys_monthly_pulse(self):
        on_actions = "common/on_actions/extra_on_actions.txt"
        self.assertIn("te_navy_model_backfill_on_action", _block(on_actions, "on_monthly_pulse_country"))
        self.assertIn("te_navy_model_backfill = yes", _block(on_actions, "te_navy_model_backfill_on_action"))


if __name__ == "__main__":
    unittest.main()
