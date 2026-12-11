"""Regional Blocs slice (b): Regional Diversity, the unitary drag and the federal relief (plan
docs/superpowers/plans/2026-12-10-pa-regional-blocs.md § Slice (b)). What is pinned:

- each of the three modifiers has one refresh site, removed before it is added: te_rb_unitary_drag in
  te_rb_drag_refresh (and the teardown removes it), te_rb_outlier and te_rb_member_relief in te_rb_state_pulse, which
  only the Private Actors state pulse calls;
- the laws' factors are the weights table's, Feudal Contracts bearing the drag in full with no relief (owner,
  2026-12-10), and each law's display lines (te_rb_display_types.txt) match them;
- the relief never exceeds te_rb_relief_max, at most 0.8, and only Federal System and Devolution give it;
- the give-back joins the grants' bureaucracy sum, not a refresh site of its own;
- the figure reads culture only in te_rb_div_culture, through primary_cultures_percent_state (identity bar).

Run: .venv/bin/python -m pytest test_rb_diversity.py -q
"""

import re
import sys
import unittest
from pathlib import Path

from test_rb_blocs import EFFECTS, bare, text, top_level

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "scripts/generators/data"))
import rb_weights  # noqa: E402

MODS = {"te_rb_unitary_drag": {"te_rb_drag_refresh"}, "te_rb_outlier": {"te_rb_state_pulse"},
        "te_rb_member_relief": {"te_rb_state_pulse"}}


class ModifierTest(unittest.TestCase):
    def test_one_refresh_site_each_removed_first(self):
        for path in ROOT.joinpath("common").rglob("*.txt"):
            src = bare(text(path))
            for mod, sites in MODS.items():
                if not re.search(rf"name\s*=\s*{mod}\b", src):
                    continue
                with self.subTest(modifier=mod, path=path.name):
                    self.assertEqual(path, EFFECTS)
                    adders = {n for n, b in top_level(path).items() if re.search(rf"name\s*=\s*{mod}\b", b)}
                    self.assertEqual(adders, sites)
                    for site in sites:
                        body = top_level(path)[site]
                        self.assertLess(body.index(f"MODIFIER = {mod}"), body.index(f"name = {mod}"))

    def test_the_state_pulse_is_the_private_actors_one(self):
        callers = [p.name for p in ROOT.joinpath("common").rglob("*.txt")
                   if "te_rb_state_pulse = yes" in bare(text(p))]
        self.assertEqual(callers, ["te_pa_trust_effects.txt"])
        self.assertIn("te_rb_state_pulse = yes", top_level(ROOT / "common/scripted_effects/te_pa_trust_effects.txt")
                      ["te_pa_state_monthly"])

    def test_the_teardown_removes_the_drag(self):
        self.assertIn("MODIFIER = te_rb_unitary_drag", top_level(EFFECTS)["te_rb_teardown"])
        self.assertIn("te_rb_teardown = yes", top_level(ROOT / "common/scripted_effects/te_pa_core_effects.txt")
                      ["te_pa_teardown"])

    def test_the_modifiers_carry_names(self):
        loc = "".join(text(p) for p in ROOT.joinpath("localization/english").glob("*.yml"))
        for mod in MODS:
            self.assertIn(f" {mod}:", loc)
            self.assertIn(f" {mod}_desc:", loc)


class LawTest(unittest.TestCase):
    LAWS = {"law_unitary_state": "law_unitary", "law_federal_system": "law_federal",
            "law_devolution": "law_devolution", "law_feudal_contracts": "law_feudal"}

    def test_feudal_bears_the_drag_in_full(self):
        self.assertEqual(rb_weights.value("law_feudal"), rb_weights.value("law_unitary"))
        self.assertEqual(rb_weights.value("law_unitary"), 1)
        self.assertLess(rb_weights.value("law_devolution"), rb_weights.value("law_federal"))

    def test_the_relief_is_capped(self):
        self.assertLessEqual(rb_weights.value("relief_max"), 0.8)
        body = top_level(EFFECTS)["te_rb_drag_refresh"]
        self.assertIn("max = te_rb_relief_max", body)
        trig = top_level(ROOT / "common/scripted_triggers/te_rb_triggers.txt")["te_rb_relief_law"]
        self.assertEqual(set(re.findall(r"law_type:(\w+)", trig)), {"law_federal_system", "law_devolution"})

    def test_each_law_displays_its_factor(self):
        laws = text(ROOT / "common/laws/extra_laws.txt")
        for law, key in self.LAWS.items():
            body = re.search(rf"^{law} = \{{(.*?)^\}}", laws, re.S | re.M).group(1)
            with self.subTest(law=law):
                shown = float(re.search(r"country_te_rb_diversity_weight_mult = ([\d.]+)", body).group(1))
                self.assertEqual(shown, rb_weights.value(key))
                relief = re.search(r"country_te_rb_bloc_relief_max_mult = ([\d.]+)", body)
                if law in ("law_federal_system", "law_devolution"):
                    self.assertEqual(float(relief.group(1)), rb_weights.value("relief_max"))
                else:
                    self.assertIsNone(relief)


class SumTest(unittest.TestCase):
    def test_the_giveback_joins_the_grants_bureaucracy(self):
        values = top_level(ROOT / "common/script_values/te_pa_pv_values.txt")["te_pa_pv_sum_bur"]
        self.assertIn("subtract = var:te_rb_giveback", values)

    def test_culture_only_through_the_primary_share(self):
        body = top_level(EFFECTS)["te_rb_div_culture"]
        self.assertIn("primary_cultures_percent_state", body)
        self.assertIsNone(re.search(r"\b(cu|rel):\w+", body))

    def test_the_primary_share_names_its_country(self):
        # The trigger's field is target_country; `target` is refused at load ("Failed to read 'target'", error.log
        # 2026-12-11) and the culture term never counted.
        for path in [*ROOT.joinpath("common").rglob("*.txt"), *ROOT.joinpath("events").rglob("*.txt")]:
            for m in re.finditer(r"primary_cultures_percent_(?:state|country)\s*=\s*\{([^}]*)\}", bare(text(path))):
                with self.subTest(path=path.name):
                    self.assertNotRegex(m.group(1), r"\btarget\s*=")


if __name__ == "__main__":
    unittest.main()
