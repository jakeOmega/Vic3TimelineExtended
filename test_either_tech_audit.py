"""Unit tests for either_tech_audit: which `OR`s of technologies it flags,
whether it calls each shown or hidden, and the comments that exempt one."""
from __future__ import annotations

import os
import tempfile
import unittest

from either_tech_audit import TechGraph, audit

# a (era 5) <- b (era 6) <- c (era 7); d (era 7) stands alone; e (era 9).
TECHS = {
    "a": {"era": 5, "pre": []},
    "b": {"era": 6, "pre": ["a"]},
    "c": {"era": 7, "pre": ["b"]},
    "d": {"era": 7, "pre": []},
    "e": {"era": 9, "pre": []},
}


def run(files: dict[str, str]):
    with tempfile.TemporaryDirectory() as root:
        for rel, text in files.items():
            path = os.path.join(root, rel)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8-sig") as fh:
                fh.write(text)
        return audit(mod_path=root, techs=TECHS)


def either(*techs: str) -> str:
    return "OR = { " + " ".join(f"has_technology_researched = {t}" for t in techs) + " }"


class GraphTests(unittest.TestCase):
    def test_a_prerequisite_through_the_chain_fails(self):
        self.assertTrue(TechGraph(TECHS).pair_reasons("a", "c"))

    def test_eras_two_apart_fail_and_one_apart_pass(self):
        g = TechGraph(TECHS)
        self.assertTrue(g.pair_reasons("d", "e"))
        self.assertEqual(g.pair_reasons("b", "d"), [])

    def test_keep_drops_descendants_and_late_eras(self):
        self.assertEqual(TechGraph(TECHS).keep(["c", "a", "e"]), ["a"])
        self.assertEqual(TechGraph(TECHS).keep(["b", "d"]), ["b", "d"])


class FlagTests(unittest.TestCase):
    def test_flags_a_prerequisite_pair_in_an_event_trigger(self):
        result = run({"events/x.txt": f"x.1 = {{\n\ttrigger = {{\n\t\t{either('a', 'c')}\n\t}}\n}}\n"})
        [flag] = result.flags
        self.assertEqual((flag.line, flag.keep, flag.shown), (3, ["a"], False))
        self.assertIn("c needs a", flag.message)

    def test_a_close_independent_pair_passes(self):
        self.assertEqual(run({"events/x.txt": f"x.1 = {{ trigger = {{ {either('b', 'd')} }} }}\n"}).flags, [])

    def test_a_technology_inside_an_and_is_not_compared(self):
        text = "t = { OR = { has_technology_researched = c AND = { rule = yes has_technology_researched = a } } }\n"
        self.assertEqual(run({"common/scripted_triggers/t.txt": text}).flags, [])

    def test_any_of_unlocking_technologies(self):
        result = run({"common/mobilization_options/m.txt": "mob = {\n\tunlocking_technologies = { a e }\n}\n",
                      "common/buildings/b.txt": "bld = {\n\tunlocking_technologies = { a e }\n}\n"})
        [flag] = result.flags
        self.assertEqual((flag.file, flag.shown), ("common/mobilization_options/m.txt", True))


class ShownTests(unittest.TestCase):
    def shown(self, text: str, rel: str = "events/x.txt", extra: dict | None = None) -> bool:
        files = {rel: text, **(extra or {})}
        [flag] = run(files).flags
        return flag.shown

    def test_a_decision_possible_is_shown(self):
        self.assertTrue(self.shown(f"dec = {{ possible = {{ {either('a', 'c')} }} }}", "common/decisions/d.txt"))

    def test_a_custom_tooltip_hides_it(self):
        self.assertFalse(self.shown(f"dec = {{ possible = {{ custom_tooltip = {{ text = t {either('a', 'c')} }} }} }}",
                                    "common/decisions/d.txt"))

    def test_a_highlighted_greyed_option_is_shown(self):
        self.assertTrue(self.shown(f"x.1 = {{ option = {{ trigger = {{ {either('a', 'c')} }} "
                                   "show_as_unavailable = { always = yes } highlighted_option = yes } }"))

    def test_a_highlighted_option_alone_is_hidden(self):
        self.assertFalse(self.shown(f"x.1 = {{ option = {{ trigger = {{ {either('a', 'c')} }} "
                                    "highlighted_option = yes } }"))

    def test_a_scripted_trigger_takes_its_callers(self):
        trig = f"my_gate = {{ {either('a', 'c')} }}\n"
        self.assertTrue(self.shown(trig, "common/scripted_triggers/t.txt",
                                   {"common/journal_entries/j.txt": "je = { possible = { my_gate = yes } }\n"}))
        self.assertFalse(self.shown(trig, "common/scripted_triggers/t.txt",
                                    {"events/e.txt": "e.1 = { trigger = { my_gate = yes } }\n"}))


class ReviewedTests(unittest.TestCase):
    def test_on_the_or_line(self):
        result = run({"events/x.txt": "x.1 = {\n\ttrigger = {\n\t\tOR = {  # REVIEWED 2026-12-11: why\n"
                                      "\t\t\thas_technology_researched = a\n\t\t\thas_technology_researched = c\n"
                                      "\t\t}\n\t}\n}\n"})
        self.assertEqual((len(result.flags), result.unreviewed), (1, []))

    def test_on_the_top_level_line(self):
        result = run({"events/x.txt": f"x.1 = {{  # REVIEWED 2026-12-11: why\n\ttrigger = {{ {either('a', 'c')} }}\n"
                                      f"\toption = {{ trigger = {{ {either('d', 'e')} }} }}\n}}\n"})
        self.assertEqual((len(result.flags), result.unreviewed), (2, []))


if __name__ == "__main__":
    unittest.main()
