"""scripts/analysis/expansion_cost.py: the model of how much script the engine expands at load, on small made-up mods."""

import sys
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "scripts" / "analysis"))
import expansion_cost as ec  # noqa: E402

EFFECTS = Path("common/scripted_effects/x.txt")
EVENTS = Path("events/x.txt")


def total(effects: str, events: str = "") -> int:
    return ec.cost({EFFECTS: effects, EVENTS: events})[0]


class CostTest(unittest.TestCase):
    # Counted by hand. `set_variable = { name = $V$ value = 1 }` is 10 tokens.
    SET = "te_set = {\n\tset_variable = { name = $V$ value = 1 }\n}\n"

    def test_a_plain_effect_is_read_once(self):
        plain = "te_plain = {\n\tset_variable = { name = a value = 1 }\n}\n"
        self.assertEqual(total(plain), 10)
        self.assertEqual(total(plain, "e.1 = { te_plain = yes te_plain = yes }"), 10 + 4 + 6)

    def test_a_parameterized_effect_is_copied_at_each_call(self):
        self.assertEqual(total(self.SET), 0)
        self.assertEqual(total(self.SET, "e.1 = { te_set = { V = a } te_set = { V = a } te_set = { V = b } }"), 4 + 30)

    def test_copies_multiply_down_a_chain(self):
        chain = self.SET + "te_two = {\n\tte_set = { V = $K$_a }\n\tte_set = { V = $K$_b }\n}\n"
        self.assertEqual(total(chain, "e.1 = { te_two = { K = p } te_two = { K = q } }"), 4 + 40)

    def test_an_effect_named_by_an_argument_is_followed(self):
        do = self.SET + "te_each = {\n\t$DO$ = { V = a }\n\t$DO$ = { V = b }\n}\n"
        self.assertEqual(total(do, "e.1 = { te_each = { DO = te_set } }"), 4 + 20)

    def test_a_default_stands_in_for_an_argument_not_given(self):
        body = "te_d = {\n\tadd = $N|5$\n}\n"
        self.assertEqual(total(body, "e.1 = { te_d = { N = 2 } te_d = yes }"), 4 + 6)

    def test_the_pieces_add_up_to_the_total(self):
        found = ec.Expansion({EFFECTS: self.SET + "te_two = {\n\tte_set = { V = $K$ }\n\tadd = 1\n}\n",
                              EVENTS: "e.1 = { te_two = { K = p } te_set = { V = c } }"})
        self.assertEqual(found.effects(), {"te_two": (3, 1), "te_set": (20, 2)})
        self.assertEqual(found.total, 4 + 23)


class BudgetTest(unittest.TestCase):
    def test_the_budget_leaves_room_under_the_largest_size_seen_to_load(self):
        self.assertLess(ec.BUDGET, ec.LOADED * 0.95)
        self.assertLess(ec.LOADED, ec.HUNG)

    def test_the_check_fails_past_the_budget(self):
        files = {EFFECTS: CostTest.SET, EVENTS: "e.1 = { te_set = { V = a } }"}
        flat = mock.Mock(files=files)
        with mock.patch.object(ec.fl, "Flattener", return_value=flat), mock.patch("builtins.print"):
            with mock.patch.object(ec, "BUDGET", 14):
                self.assertEqual(ec.main(["--check"]), 0)
            with mock.patch.object(ec, "BUDGET", 13):
                self.assertEqual(ec.main(["--check"]), 1)
        flat.run.assert_called()


if __name__ == "__main__":
    unittest.main()
