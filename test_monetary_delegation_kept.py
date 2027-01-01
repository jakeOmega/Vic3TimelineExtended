"""A player's interest rate stays delegated through a command economy (owner, 2027-01-01)."""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ON_ACTIONS = ROOT / "common/on_actions/extra_on_actions.txt"
EFFECTS = ROOT / "common/scripted_effects/te_monetary_effects.txt"
SGUIS = ROOT / "common/scripted_guis/te_monetary_sguis.txt"


def _code(path):
    """The file without comments, whitespace collapsed."""
    text = re.sub(r"#[^\n]*", "", path.read_text(encoding="utf-8-sig"))
    return re.sub(r"\s+", " ", text)


class DelegationKeptTests(unittest.TestCase):
    def test_no_law_change_writes_the_toggle(self):
        self.assertNotIn("name = te_mon_delegated ", _code(ON_ACTIONS))

    def test_only_the_take_control_button_turns_it_off(self):
        off = "set_variable = { name = te_mon_delegated value = 0 }"
        hits = {
            path.name: _code(path).count(off)
            for folder in ("common", "events")
            for path in (ROOT / folder).rglob("*.txt")
            if "te_mon_delegated" in path.read_text(encoding="utf-8-sig")
        }
        hits.pop("te_debug_monetary_events.txt", None)  # console only
        self.assertEqual({name: n for name, n in hits.items() if n}, {SGUIS.name: 1})

    def test_an_older_save_is_put_back_once(self):
        self.assertIn(
            "if = { limit = { NOT = { has_variable = te_mon_delegated_kept } } "
            "if = { limit = { te_mon_is_command = yes } "
            "set_variable = { name = te_mon_delegated value = 1 } } "
            "set_variable = { name = te_mon_delegated_kept value = 1 } }",
            _code(EFFECTS),
        )


if __name__ == "__main__":
    unittest.main()
