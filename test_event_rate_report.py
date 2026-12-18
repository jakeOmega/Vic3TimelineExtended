"""scripts/analysis/event_rate_report.py: the parser, the gates, and the
rates of a small made-up vanilla and mod."""
import math
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "scripts", "analysis"))
import event_rate_report as R  # noqa: E402

VANILLA = {
    "common/on_actions/00_code.txt": """
on_monthly_pulse_country = {
	random_events = {
		chance_to_happen = 10
		1 = a.1
		1 = a.2
	}
	on_actions = { roll_with_cooldown }
}
on_yearly_pulse_country = {
	events = { a.4 a.6 }
}
on_law_enacted = { effect = { trigger_event = { id = a.5 } } }
""",
    "common/journal_entries/00_je.txt": """
je_standing = {
	possible = { always = yes }
	on_monthly_pulse = { effect = { random = { chance = 50 trigger_event = { id = j.1 } } } }
	outcome = { flags = { hidden invalid_outcome } trigger = { always = no } }
}
je_episode = {
	possible = { has_technology_researched = late_tech }
	on_monthly_pulse = { effect = { random = { chance = 50 trigger_event = j.2 } } }
	outcome = { header = done trigger = { always = yes } }
}
""",
    "common/technology/technologies/00_tech.txt": "late_tech = { era = era_4 }\n",
    "events/a.txt": """
namespace = a
a.1 = { type = country_event }
a.2 = { type = country_event trigger = { c:GBR ?= this } }
a.4 = { type = country_event cooldown = { years = 4 } }
a.5 = { type = country_event }
a.6 = {
	type = country_event
	option = { trigger_event = { id = a.7 } }
	option = { }
}
a.7 = { type = country_event option = { trigger_event = { id = a.6 } } }
""",
    "events/j.txt": "namespace = j\nj.1 = { type = country_event }\nj.2 = { type = country_event }\n",
}
MOD = {
    "common/on_actions/te.txt": """
roll_with_cooldown = {
	effect = {
		if = {
			limit = { NOT = { has_variable = te_cd } }
			random_list = {
				9 = { }
				1 = {
					trigger_event = { id = m.1 }
					set_variable = { name = te_cd months = 12 }
				}
			}
		}
		if = {
			limit = { NOT = { has_global_variable = te_seen } }
			set_global_variable = te_seen
			trigger_event = { id = m.2 }
		}
		if = {
			limit = { NOT = { has_variable = te_open } }
			set_variable = te_open
			trigger_event = { id = m.5 }
		}
		random = {
			chance = 10
			random_list = {
				1 = { trigger_event = { id = m.3 } }
				1 = { trigger_event = { id = m.4 } }
			}
		}
	}
}
""",
    "events/m.txt": """
namespace = m
m.1 = { type = country_event }
m.2 = { type = country_event }
m.3 = { type = country_event }
m.4 = { type = country_event }
m.5 = { type = country_event option = { remove_variable = te_open } }
""",
    "events/te_debug_x.txt": "namespace = te_debug_x\nte_debug_x.1 = { type = country_event }\n",
}


def write_tree(root, files):
    for rel, text in files.items():
        path = os.path.join(root, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8-sig") as fh:
            fh.write(text)


class ParseTest(unittest.TestCase):
    def test_keeps_order_repeats_and_bare_words(self):
        block = R.parse('a = { b = 1 b = 2 c "q r" } # x = y\nif = { } else = { }')
        self.assertEqual([k for k, _o, _v in block], ["a", "if", "else"])
        self.assertEqual(R.get_all(block[0][2], "b"), ["1", "2"])
        self.assertEqual(block[0][2][2:], [("c", None, None), ('"q r"', None, None)])

    def test_operators(self):
        self.assertEqual(R.parse("c:GBR ?= this x >= 3"), [("c:GBR", "?=", "this"), ("x", ">=", "3")])


class ModelTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        vanilla, mod = os.path.join(cls.tmp.name, "v"), os.path.join(cls.tmp.name, "m")
        write_tree(vanilla, VANILLA)
        write_tree(mod, MOD)
        cls.a = R.analyse([(vanilla, "vanilla"), (mod, "mod")], years=100.0)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def rate(self, eid, scenario="generic", runs="always", era=-1):
        return getattr(self.a, runs)[scenario].event_out[eid][era]

    def close(self, got, want):
        self.assertTrue(math.isclose(got, want, rel_tol=1e-9, abs_tol=1e-12), (got, want))

    def test_pool_shares_and_the_specific_event(self):
        # 12 rolls a year at 10%: one event. The generic country never gets
        # the GBR one, so the other takes the whole pool.
        self.close(self.rate("a.1")[0], 1.2)
        self.close(self.rate("a.2")[0], 0.0)
        self.close(self.rate("a.1", "all")[0], 0.6)
        self.close(self.rate("a.2", "all")[0], 0.6)

    def test_variable_cooldown_caps_the_roll(self):
        # 1.2 a year behind a variable set for a year: 1.2 / (1 + 1.2).
        self.close(self.rate("m.1")[0], 1.2 / 2.2)
        self.assertEqual(self.a.full["generic"].groups, {"te_cd": 1.0, "te_seen": 100.0})

    def test_flag_nothing_removes_is_once_a_game(self):
        # 12 a year behind a flag set for good: 12 / (1 + 12 * 100 years).
        self.close(self.rate("m.2")[1], 12.0 / 1201.0)

    def test_flag_something_removes_is_a_latch_not_a_cap(self):
        self.close(self.rate("m.5")[1], 12.0)

    def test_choice_inside_a_chance_stays_random(self):
        rnd, det = self.rate("m.3")
        self.close(rnd, 0.6)
        self.close(det, 0.0)

    def test_state_driven_event_is_capped_by_its_cooldown(self):
        rnd, det = self.rate("a.4")
        self.close(rnd, 0.0)
        self.close(det, 1.0 / (1.0 + 4.0))

    def test_loop_is_walked_once(self):
        self.assertEqual(self.a.model.loop_edges, 1)
        self.close(self.rate("a.6")[1], 1.0)
        self.close(self.rate("a.7")[1], 0.5)

    def test_standing_entry_is_always_on_and_an_episode_is_not(self):
        self.close(self.rate("j.1")[0], 6.0)
        self.close(self.rate("j.2")[0], 0.0)
        self.close(self.rate("j.2", runs="full")[0], 6.0)
        self.close(self.rate("j.2", runs="full", era=3)[0], 0.0)   # its technology is era 4
        self.assertEqual(self.a.reach_class["j.1"], "always")
        self.assertEqual(self.a.reach_class["j.2"], "episode")

    def test_classes_and_debug_files(self):
        self.assertEqual(self.a.reach_class["a.5"], "reactive")
        self.assertNotIn("te_debug_x.1", self.a.u.events)

    def test_uncapped_lists_state_driven_events_without_a_cap(self):
        self.assertEqual([row[0] for row in R.uncapped(self.a, "mod")], ["m.5"])
        ids = [row[0] for row in R.uncapped(self.a, "vanilla")]
        self.assertEqual(ids, ["a.6", "a.7"])   # a.4 has a cooldown, a.1 a chance

    def test_report_renders(self):
        text = R.render(self.a, 100.0, 10)
        self.assertIn("| `m` | 5 | 1.745 |", text)
        self.assertIn("`je_episode`", text)


if __name__ == "__main__":
    unittest.main()
