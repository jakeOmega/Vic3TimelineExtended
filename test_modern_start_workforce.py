"""companions/modern_start_2026: how many of its people a country puts to work, kept to what the jobs are planned for (docs/workforce_method.md)."""
import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

import conftest  # noqa: F401  (stands in for the game's paths)

REPO = Path(__file__).resolve().parent
MOD = REPO / "companions" / "modern_start_2026"
FILE = MOD / "common/script_values/zz_te_modern_start_workforce.txt"
LOC = MOD / "localization/english/replace/te_modern_start_workforce_l_english.yml"

MODEL = """
import json, sys
sys.path[:0] = sys.argv[1:]
from ages_effects import rows
print(json.dumps([[r["tag"], r["people"], r["real"]] for r in rows()]))
"""


def read(path):
    return path.read_text(encoding="utf-8-sig")


def block(text, name):
    return re.search(rf"^{name} = \{{\n(.*?)^\}}", text, re.S | re.M).group(1)


class WorkforceTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.scale = float(re.search(r"te_modern_start_workforce_scale = \{ value = ([\d.]+) \}", read(FILE)).group(1))

    def test_the_target_is_the_main_mods_times_one_scale(self):
        # Every country alike: the main mod's own lines, then the scale. If this fails, the main mod's target has changed: copy it
        main = next(p for p in (REPO / "common/script_values").glob("*.txt") if "\nte_demog_wf_target = {" in read(p))
        self.assertEqual(block(read(main), "te_demog_wf_target") + "\tmultiply = te_modern_start_workforce_scale\n",
                         block(read(FILE), "te_demog_wf_target"))
        self.assertGreater(FILE.name, main.name)

    def test_the_world_stays_at_what_the_jobs_are_planned_for(self):
        planned = float(re.search(r"^WORKING = ([\d.]+)", read(MOD / "tools/build_economy.py"), re.M).group(1))
        paths = [str(MOD / "tools"), str(REPO / "scripts/analysis"), str(REPO)]
        run = subprocess.run([sys.executable, "-c", MODEL, *paths], capture_output=True, text=True, timeout=240, check=False)
        self.assertEqual(0, run.returncode, run.stderr)
        rows = json.loads(run.stdout)
        world = sum(people * share for _, people, share in rows) / sum(people for _, people, _ in rows)
        self.assertAlmostEqual(planned, world * self.scale, delta=0.005)

    def test_the_panel_says_so_in_the_main_mods_words(self):
        main = read(REPO / "localization/english/te_miscellaneous_l_english.yml")
        for key in ("te_demog_wk_full", "te_demog_st_wk_engine"):
            theirs = re.search(rf'^ {key}:\d* "(.*)"$', main, re.M).group(1)
            ours = re.search(rf'^ {key}: "(.*)"$', read(LOC), re.M).group(1)
            self.assertTrue(ours.startswith(theirs + " In this start "), f"{key}: the main mod's text has changed")

    def test_the_checks_run(self):
        pulse = read(MOD / "common/on_actions/zz_te_modern_start_workforce_on_actions.txt")
        effects = read(MOD / "common/scripted_effects/te_modern_start_workforce.txt")
        for name in re.findall(r"^(te_\w+) = \{", effects, re.M):
            self.assertIn(f"{name} = yes", pulse)


if __name__ == "__main__":
    unittest.main()
