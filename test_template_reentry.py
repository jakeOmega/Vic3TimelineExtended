"""scripts/analysis/template_reentry.py: effects and triggers with parameters that lead back to themselves, on small made-up mods."""

import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "scripts" / "analysis"))
import template_reentry as tr  # noqa: E402

EFFECTS = "common/scripted_effects/x.txt"
TRIGGERS = "common/scripted_triggers/x.txt"
EVENTS = "events/x.txt"

# The shape read from the stuck process: the name of the inner call is built from a parameter.
EACH = "te_each = {\n\tte_$DO$ = { N = 1 }\n\tte_$DO$ = { N = 2 }\n}\n"
ENGAGED = "te_engaged = {\n\tset_variable = a_$N$\n\tte_each = { DO = add }\n}\n"
ADD = "te_add = {\n\tset_variable = b_$N$\n}\n"


def loops(effects: str, events: str = "", triggers: str = "", plain: bool = False) -> dict:
    return tr.Templates({EFFECTS: effects, EVENTS: events, TRIGGERS: triggers}).loops(plain)


class LoopTest(unittest.TestCase):
    def test_a_name_built_from_a_parameter_leads_back(self):
        found = loops(EACH + ENGAGED + ADD, "e.1 = { te_each = { DO = engaged } }")
        self.assertIn("te_each", found)
        self.assertEqual([name for name, _ in found["te_each"]], ["te_each", "te_engaged", "te_each"])

    def test_an_effect_of_its_own_for_the_inner_call_ends_it(self):
        inner = EACH.replace("te_each", "te_each_foe")
        fixed = EACH + inner + ENGAGED.replace("te_each", "te_each_foe") + ADD
        self.assertEqual(loops(fixed, "e.1 = { te_each = { DO = engaged } }"), {})

    def test_the_same_effect_twice_on_separate_paths_is_no_loop(self):
        self.assertEqual(loops(EACH + ADD, "e.1 = { te_each = { DO = add } te_each = { DO = add } }"), {})

    def test_direct_recursion(self):
        self.assertIn("te_r", loops("te_r = {\n\tset_variable = a_$N$\n\tte_r = { N = 2 }\n}\n"))

    def test_a_loop_called_from_nowhere_is_found(self):
        self.assertIn("te_a", loops("te_a = { set_variable = $N$ te_b = { N = $N$ } }\n"
                                    "te_b = { set_variable = $N$ te_a = { N = 2 } }\n"))

    def test_triggers(self):
        self.assertIn("te_t", loops("", triggers="te_t = { var:$N$ = 1 NOT = { te_t = { N = b } } }\n"))

    def test_a_loop_through_an_effect_without_parameters_is_told_apart(self):
        script = "te_a = { set_variable = $N$ te_plain = yes }\nte_plain = { te_a = { N = 2 } }\n"
        self.assertEqual(loops(script), {})
        self.assertIn("te_a", loops(script, plain=True))

    def test_a_comment_is_not_a_call(self):
        self.assertEqual(loops("te_r = {\n\tset_variable = a_$N$ # te_r = { N = 2 }\n}\n"), {})


class CheckTest(unittest.TestCase):
    def run_check(self, files: dict[str, str]) -> tuple[int, str]:
        with tempfile.TemporaryDirectory() as tmp:
            for rel, text in files.items():
                path = Path(tmp) / rel
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text, encoding="utf-8-sig")
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                code = tr.main(["--check", "--root", tmp])
        return code, out.getvalue()

    def test_a_start_that_makes_a_loop_with_the_main_mod_fails(self):
        main = {EFFECTS: EACH + ADD}
        self.assertEqual(self.run_check(main)[0], 0)
        code, out = self.run_check({**main, "companions/late_start_1946/common/scripted_effects/y.txt": ENGAGED,
                                    "companions/late_start_1946/events/y.txt": "e.2 = { te_each = { DO = engaged } }"})
        self.assertEqual(code, 1)
        self.assertIn("te_each { DO = engaged }", out)


if __name__ == "__main__":
    unittest.main()
