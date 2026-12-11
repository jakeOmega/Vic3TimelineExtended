"""Private Actors: the colonial hooks, step 1 (the systems-integration scoping's colonial points 1, 2 and 5; the owner's
go-ahead, 2026-12-11; docs/systems/mod_systems/private_actors.md § The Colonial Empire).

Each quarter every firm and organization's share of the Colonial Empire's stability bar is kept on it (te_pa_ce_term,
te_pa_ce_side) and summed on its country (te_pa_ce_ind, te_pa_ce_imp), which the bar's two leaves read. Pinned here:

- the imperial side is read off the parsed ideologies, the movements' own and their leaders' (te_pa_gen_org_imperial);
- the quarter's wiring: the sums zeroed before the walks, each firm and organization adding, held to the caps after;
- the bar's two lines, the widget's row and each actor page's line (the rule for every hook: both ends);
- the drain's arithmetic, against the script's constants.

Run: .venv/bin/python -m pytest test_pa_colonial.py -q
"""

import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "scripts" / "generators"))

import private_actors_config as cfg  # noqa: E402


def read(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8-sig")


def body(relative: str, name: str) -> str:
    return read(relative).split(f"\n{name} = {{", 1)[1].split("\n}", 1)[0]


def constant(name: str) -> float:
    return float(re.search(rf"(?m)^{name} = (-?[\d.]+)$", read("common/script_values/te_pa_ce_values.txt")).group(1))


def loc() -> dict:
    out = {}
    for path in (ROOT / "localization" / "english").glob("*.yml"):
        out.update(dict(re.findall(r'^ ([\w.]+):\d* "(.*)"', path.read_text(encoding="utf-8-sig"), re.M)))
    return out


CORE = "common/scripted_effects/te_pa_core_effects.txt"
CE = "common/scripted_effects/te_pa_ce_effects.txt"


class ImperialTest(unittest.TestCase):
    def test_the_imperial_types(self):
        text = body("common/script_values/te_pa_gen_values.txt", "te_pa_gen_org_imperial")
        types = set(re.findall(r"is_political_movement_type = (\w+)", text))
        # the jingoist leader's movements, the pro-slavery movement's colonial ideology, the modernizers' plutocrats
        self.assertEqual(types, {"movement_reactionary", "movement_cultural_majority", "movement_bonapartist",
                                 "movement_meiji_restorationist", "movement_cossack", "movement_pro_slavery",
                                 "movement_modernizer"})
        self.assertEqual(cfg.CE_IMPERIAL_LAWS, ("law_colonial_exploitation", "law_colonial_resettlement"))


class WiringTest(unittest.TestCase):
    def test_the_quarter(self):
        quarter = body(CORE, "te_pa_quarter")
        start, firm = quarter.index("te_pa_ce_start = yes"), quarter.index("te_pa_ce_firm_add = yes")
        end = quarter.index("te_pa_ce_end = yes")
        self.assertLess(start, quarter.index("every_company = {"))
        self.assertLess(start, firm)
        self.assertLess(quarter.index("te_pa_ca_quarter = yes"), end)
        ma = body("common/scripted_effects/te_pa_ma_effects.txt", "te_pa_ma_quarter_one")
        self.assertLess(ma.index("te_pa_ce_org_add = yes"), ma.rindex("te_pa_row_sync = yes"))
        self.assertIn("te_pa_ce_clear = yes", body(CORE, "te_pa_teardown"))

    def test_the_row_copy_beside_the_policies(self):
        text = read(CORE)
        self.assertEqual(text.count("te_pa_ce_row_copy = yes"), 2, "the firm's and the organization's syncs")
        for m in re.finditer(r"te_pa_ce_row_copy = yes", text):
            self.assertIn("te_pa_gen_ps_row_copy = yes", text[m.start() - 80:m.start()])

    def test_the_sums_are_capped(self):
        end = body(CE, "te_pa_ce_end")
        self.assertIn("min = te_pa_ce_ind_min max = 0", end)
        self.assertIn("min = 0 max = te_pa_ce_imp_cap", end)
        self.assertEqual(constant("te_pa_ce_ind_min"), -1)
        self.assertEqual(constant("te_pa_ce_imp_cap"), 0.5)

    def test_the_culture_is_read_at_the_turn(self):
        # the organizations' identity rule: the people are read only as a test's value, at the turn
        turn = body("common/scripted_effects/te_pa_orgv_c_effects.txt", "te_pa_orgv_c_turn")
        self.assertIn("te_pa_orgv_c_colony_read = yes", turn)
        read_ = body("common/scripted_effects/te_pa_orgv_c_effects.txt", "te_pa_orgv_c_colony_read")
        self.assertIn("is_homeland = scope:te_pa_orgv_mv.culture", read_)
        self.assertIn("te_jmap_ce_colony = yes", read_)
        self.assertIn("te_pa_ce_col_people", cfg.MA_MIRROR_FIELDS)
        for field in ("te_pa_ce_term", "te_pa_ce_side"):
            self.assertIn(field, cfg.MA_DERIVED_FIELDS)


class BarTest(unittest.TestCase):
    VALUES = "common/script_values/colonial_empire_values.txt"

    def test_two_lines_on_the_bar(self):
        bar = read("common/scripted_progress_bars/extra_progress_bars.txt")
        for leaf, key in (("independence_orgs", "colonial_independence_orgs_tt"),
                          ("colonial_interest", "colonial_colonial_interest_tt")):
            self.assertIn(f'desc = "{key}"\n\t\t\tvalue = owner.colonial_stability_term_{leaf}', bar)
            self.assertIn(key, loc())
        self.assertLess(bar.index("colonial_stability_term_colonial_interest"), bar.index("colonial_drift_cap_tt"))

    def test_the_leaves_and_the_group(self):
        self.assertIn("value = te_pa_ce_ind_country", body(self.VALUES, "colonial_stability_term_independence_orgs"))
        self.assertIn("value = te_pa_ce_imp_country", body(self.VALUES, "colonial_stability_term_colonial_interest"))
        group = body(self.VALUES, "colonial_stability_drift_actors")
        self.assertIn("colonial_stability_term_independence_orgs", group)
        self.assertIn("colonial_stability_term_colonial_interest", group)
        for total in ("colonial_stability_drift_uncapped", "colonial_stability_drift_uncapped_display"):
            self.assertIn("add = colonial_stability_drift_actors", body(self.VALUES, total))

    def test_the_widget_row(self):
        gui = read("gui/journal_entry_widgets/colonial_empire_widget.gui")
        self.assertIn('text = "je_colonial_empire_drift_actors"', gui)
        self.assertIn('tooltip = "je_colonial_empire_drift_actors_tt"', gui)


class ActorSideTest(unittest.TestCase):
    def test_each_page_draws_its_line(self):
        movement = read("gui/te_pa_movement.gui")
        for side, tt in ((1, "te_pa_ce_line_ind_tt"), (2, "te_pa_ce_line_imp_tt")):
            self.assertIn(f"GetVariableValue('te_pa_r_ce_side'), '(CFixedPoint){side}' )", movement)
            self.assertIn(f'tooltip = "{tt}"', movement)
        window = read("gui/te_pa_window.gui")
        self.assertEqual(window.count('tooltip = "te_pa_ce_line_firm_tt"'), 2, "the summary and the details")
        keys = loc()
        self.assertIn("te_pa_r_ce_term", keys["te_pa_ce_line"])
        for name in ("te_pa_ce_ind_militant", "te_pa_ce_ind_underground", "te_pa_ce_ind_armed"):
            self.assertIn(f"ScriptValue('{name}')", keys["te_pa_ce_line_ind_tt"])


class DrainTest(unittest.TestCase):
    """te_pa_ce_ind_value, modelled: nothing while Moderate; by stage, half at strength 0, full at 100."""

    def model(self, stage: int, strength: float) -> float:
        if stage < 2:
            return 0.0
        base = {2: constant("te_pa_ce_ind_militant"), 3: constant("te_pa_ce_ind_underground"),
                4: constant("te_pa_ce_ind_armed")}[min(stage, 4)]
        floor = constant("te_pa_ce_ind_floor")
        factor = min(max(strength / 100, 0), 1) * (1 - floor) + floor
        return -base * factor

    def test_readings(self):
        for stage, strength, want in ((1, 100, 0), (2, 100, -0.1), (2, 0, -0.05), (3, 50, -0.15), (4, 100, -0.4),
                                      (4, 0, -0.2)):
            with self.subTest(stage=stage, strength=strength):
                self.assertAlmostEqual(self.model(stage, strength), want)

    def test_the_script_has_the_models_shape(self):
        text = body("common/script_values/te_pa_ce_values.txt", "te_pa_ce_ind_value")
        self.assertIn("limit = { te_pa_v_stage >= 2 }", text)
        self.assertIn("multiply = te_pa_ce_strength_factor", text)
        self.assertIn("multiply = -1", text)
        factor = body("common/script_values/te_pa_ce_values.txt", "te_pa_ce_strength_factor")
        self.assertIn("add = te_pa_ce_ind_floor", factor)


if __name__ == "__main__":
    unittest.main()
