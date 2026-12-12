"""Regional Blocs slice (b): Regional Diversity, the unitary drag and the federal relief (plan
docs/superpowers/plans/2026-12-10-pa-regional-blocs.md § Slice (b)). What is pinned:

- each of the four modifiers has one refresh site, removed before it is added: te_rb_unitary_drag and its mirror
  te_rb_cohesion in te_rb_drag_refresh (and the teardown removes both), te_rb_outlier and te_rb_member_relief in te_rb_state_pulse, which
  only the Private Actors state pulse calls;
- the laws' factors are the weights table's, Feudal Contracts bearing the drag in full with no relief (owner,
  2026-12-10), and each law's display lines (te_rb_display_types.txt) match them;
- the relief never exceeds te_rb_relief_max, at most 0.8, and only Federal System and Devolution give it;
- the give-back joins the grants' bureaucracy sum, not a refresh site of its own;
- the figure reads culture only in te_rb_div_culture, through primary_cultures_percent_state (identity bar);
- the neutral point (owner, 2026-12-11): the drag is the figure's distance from te_rb_div_neutral, signed, relief
  lifting only a drag; cohesion is the drag's values reversed; nothing caps the figure at 100;
- the breakdown's five terms add up to the figure, and every largest-term code the card names has its words.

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

MODS = {"te_rb_unitary_drag": {"te_rb_drag_refresh"}, "te_rb_cohesion": {"te_rb_drag_refresh"},
        "te_rb_outlier": {"te_rb_state_pulse"},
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
        self.assertIn("MODIFIER = te_rb_cohesion", top_level(EFFECTS)["te_rb_teardown"])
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

    def test_feudal_takes_neither_drag_nor_cohesion(self):
        # owner, 2026-12-11: the regions run by their own lords (replacing 2026-12-10's full drag)
        self.assertEqual(rb_weights.value("law_feudal"), 0)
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
                shown = re.search(r"country_te_rb_diversity_weight_mult = ([\d.]+)", body)
                # a law that takes none of the effect shows no line
                self.assertEqual(float(shown.group(1)) if shown else 0, rb_weights.value(key))
                relief = re.search(r"country_te_rb_bloc_relief_max_mult = ([\d.]+)", body)
                if law in ("law_federal_system", "law_devolution"):
                    self.assertEqual(float(relief.group(1)), rb_weights.value("relief_max"))
                else:
                    self.assertIsNone(relief)


class SumTest(unittest.TestCase):
    def test_the_giveback_joins_the_grants_bureaucracy(self):
        values = top_level(ROOT / "common/script_values/te_pa_pv_values.txt")["te_pa_pv_sum_bur"]
        self.assertIn("subtract = var:te_rb_giveback", values)

    def test_the_faith_term_is_half_the_culture_term(self):
        self.assertEqual(rb_weights.value("div_rel_w"), rb_weights.value("div_cult_w") / 2)
        body = top_level(EFFECTS)["te_rb_div_culture"]
        self.assertIn("religion = { save_scope_as = te_rb_dv_rel }", body)
        self.assertIn('"religion_percent_state(scope:te_rb_dv_rel)"', top_level(VALUES)["te_rb_dv_rel_share"])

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


MODIFIERS = ROOT / "common/static_modifiers/extra_modifiers.txt"
VALUES = ROOT / "common/script_values/te_rb_values.txt"


def _mod_values(name):
    body = top_level(MODIFIERS)[name]
    return {k: float(v) for k, v in re.findall(r"^\s*(\w+)\s*=\s*(-?[\d.]+)\s*$", body, re.M)}


class NeutralPointTest(unittest.TestCase):
    """Regional Diversity costs nothing at te_rb_div_neutral (owner, 2026-12-11): a drag above it, cohesion below."""

    def test_the_neutral_point_is_fifty(self):
        self.assertEqual(rb_weights.value("div_neutral"), 50)
        self.assertEqual(rb_weights.value("outlier_min"), rb_weights.value("div_neutral") / 100)

    def test_cohesion_is_the_drag_reversed(self):
        drag, coh = _mod_values("te_rb_unitary_drag"), _mod_values("te_rb_cohesion")
        self.assertEqual(set(drag), set(coh))
        for key, value in drag.items():
            with self.subTest(modifier=key):
                self.assertEqual(coh[key], -value)

    def test_the_drag_is_signed_from_the_neutral_point(self):
        body = top_level(EFFECTS)["te_rb_drag_refresh"]
        self.assertRegex(body, r"name = te_rb_drag value = \{ value = var:te_rb_div subtract = te_rb_div_neutral "
                               r"divide = te_rb_div_neutral multiply = te_rb_law_factor \}")
        # relief lifts a drag only, never the cohesion
        relief = body.index("multiply = { value = 1 subtract = var:te_rb_relief }")
        self.assertLess(body.rindex("var:te_rb_drag > 0", 0, relief), relief)
        self.assertIn("name = te_rb_cohesion multiplier = local_var:te_rb_coh", body)
        self.assertIn("var:te_rb_drag < -0.005", body)

    def test_nothing_caps_the_figure_at_a_hundred(self):
        store = top_level(EFFECTS)["te_rb_div_store"]
        line = re.search(r"name = te_rb_div value = \{([^}]*)\}", store).group(1)
        self.assertNotIn("max", line)
        self.assertNotIn("value = 1 }", top_level(EFFECTS)["te_rb_div_culture"])
        self.assertIn("max = te_rb_div_prof_cap", top_level(VALUES)["te_rb_dv_prof"])

    def test_an_outlier_is_scaled_from_its_own_line(self):
        body = top_level(VALUES)["te_rb_out_now"]
        for part in ("subtract = te_rb_outlier_min", "divide = te_rb_outlier_min", "multiply = owner.var:te_rb_bear"):
            self.assertIn(part, body)
        self.assertIn("set_variable = { name = te_rb_out_m value = te_rb_out_now }", top_level(EFFECTS)["te_rb_state_pulse"])


class BreakdownTest(unittest.TestCase):
    TERMS = ("agr", "ind", "urb", "slv")

    def test_the_four_shares_and_culture_add_up_to_the_figure(self):
        store = top_level(EFFECTS)["te_rb_div_store"]
        for d in self.TERMS:
            with self.subTest(term=d):
                self.assertIn(f"te_rb_dv_part_{d} multiply = var:te_rb_w", store)
                part = top_level(VALUES)[f"te_rb_dv_part_{d}"]
                for f in (f"te_rb_agap_{d}", "divide = te_rb_div_prof_full", "multiply = te_rb_dv_cap_scale",
                          "multiply = te_rb_div_prof_w"):
                    self.assertIn(f, part)
        self.assertIn("var:te_rb_dv_cu multiply = var:te_rb_w", store)
        self.assertIn("var:te_rb_dv_re multiply = var:te_rb_w", store)
        for d in (*self.TERMS, "cul", "rel"):
            self.assertIn(f"name = te_rb_dc_{d} value", store)

    def test_every_largest_term_has_its_words(self):
        axis = top_level(EFFECTS)["te_rb_dv_axis"]
        codes = {int(c) for c in re.findall(r"name = te_rb_dv_ax value = (\d+)", axis)}
        self.assertEqual(codes, {0, 1, 2, 3, 4, 5, 6})
        custom = text(ROOT / "common/customizable_localization/te_rb_div_custom_loc.txt")
        loc = "".join(text(p) for p in ROOT.joinpath("localization/english").glob("*.yml"))
        for k in (1, 2, 3):
            body = re.search(rf"^te_rb_dt{k}_how = \{{(.*?)^\}}", custom, re.S | re.M).group(1)
            got = {int(c) for c in re.findall(rf"var:te_rb_dt{k}_ax \?= (-?\d+)", body)}
            self.assertEqual(got, {1, -1, 2, -2, 3, -3, 4, -4, 5, 6})
            for key in set(re.findall(r"localization_key = (\w+)", body)):
                with self.subTest(key=key):
                    self.assertIn(f" {key}:", loc)
            self.assertIn(f"te_rb_dt{k}_how", loc)


class MultilingualTest(unittest.TestCase):
    """Multilingual Federalism weakens the culture term (owner, 2026-12-12): the figure, the law's tooltip and the
    breakdown all show it, and the figure is read again within the month of the law changing."""

    def test_the_culture_term_follows_the_law(self):
        keep = rb_weights.value("div_cult_multilingual")
        self.assertGreater(keep, 0)
        self.assertLess(keep, 1)
        now = top_level(VALUES)["te_rb_div_cult_w_now"]
        self.assertIn("value = te_rb_div_cult_w", now)
        self.assertIn("has_law = law_type:law_multilingual_federalism", now)
        self.assertIn("multiply = te_rb_div_cult_multilingual", now)
        body = top_level(EFFECTS)["te_rb_div_culture"]
        self.assertIn("value = te_rb_div_cult_w_now", body)
        self.assertNotIn("value = te_rb_div_cult_w }", body)
        self.assertNotIn("add = te_rb_div_cult_w }", body)

    def test_the_law_displays_its_cut(self):
        laws = text(ROOT / "common/laws/extra_laws.txt")
        body = re.search(r"^law_multilingual_federalism = \{(.*?)^\}", laws, re.S | re.M).group(1)
        shown = float(re.search(r"country_te_rb_culture_diversity_mult = (-?[\d.]+)", body).group(1))
        self.assertAlmostEqual(shown, rb_weights.value("div_cult_multilingual") - 1)
        # no other law carries the line
        self.assertEqual(laws.count("country_te_rb_culture_diversity_mult ="), 1)

    def test_the_breakdown_names_the_law(self):
        loc = "".join(text(p) for p in ROOT.joinpath("localization/english").glob("*.yml"))
        line = re.search(r" te_rb_div_breakdown:0 \"(.*)\"", loc).group(1)
        self.assertIn("Other cultures: #v [Country.MakeScope.Var('te_rb_dc_cul').GetValue|0]#![Country.GetCustom('te_rb_div_lang')]", line)
        self.assertIn("te_rb_dc_lang", re.search(r" te_rb_div_lang_note:0 \"(.*)\"", loc).group(1))
        store = top_level(EFFECTS)["te_rb_div_store"]
        self.assertIn("name = te_rb_dc_lang value", store)
        self.assertIn("name = te_rb_div_ml value = 1", store)

    def test_a_change_of_law_is_read_within_the_month(self):
        month = top_level(EFFECTS)["te_rb_country_month"]
        self.assertLess(month.index("te_rb_div_reread = yes"), month.index("te_rb_drag_refresh = yes"))
        reread = top_level(EFFECTS)["te_rb_div_reread"]
        self.assertIn("te_rb_div_store = yes", reread)
        self.assertIn("has_variable = te_rb_div_ml", reread)


if __name__ == "__main__":
    unittest.main()
