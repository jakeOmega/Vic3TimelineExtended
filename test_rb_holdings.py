"""Regional Blocs slice (c1): a bloc's holdings, Leverage and aims (plan docs/superpowers/plans/
2026-12-10-pa-regional-blocs.md § c1). What is pinned:

- the four holdings run the strength module's step and buying on the bloc (te_rb_quarter, called at
  te_pa_ca_quarter_one's mark for a bloc alone), each with the six values the module reads and a ceiling-terms list
  whose terms add up to its ceiling;
- the law's ceilings (owner, 2026-12-10): a unitary lobby holds its Caucus alone, at te_rb_h_unitary of the base;
  Federal System, Devolution and Feudal Contracts hold all four at full ceilings;
- the two state modifiers (the Development Board, the State Guard) have one refresh site, the slice b state pulse,
  removed before added, and their figures are the weights table's;
- Leverage's terms add up to it and a unitary lobby's stays under te_rb_lev_unitary_max; Feudal Contracts rests
  te_rb_lev_feudal (15) higher;
- the aims: four codes, a held bonus, the pick at the bloc's turn, ledger 760-763; Policy Alignment's law comes from
  its first defining trait, never culture;
- the page's two sections and the row fields they read.

Run: .venv/bin/python -m pytest test_rb_holdings.py -q
"""

import re
import sys
import unittest
from pathlib import Path

from test_rb_blocs import EFFECTS, bare, text, top_level

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "scripts/generators/data"))
import rb_weights  # noqa: E402

HOLD_VALUES = ROOT / "common/script_values/te_rb_hold_values.txt"
TRIGGERS = ROOT / "common/scripted_triggers/te_rb_triggers.txt"
CA_EFFECTS = ROOT / "common/scripted_effects/te_pa_ca_effects.txt"
MODIFIERS = ROOT / "common/static_modifiers/extra_modifiers.txt"
GUI = ROOT / "gui/te_pa_ca.gui"
HOLDINGS = ("rba", "rbd", "rbc", "rbg")
LAWS = ("unitary", "federal", "devolution", "feudal")


def w(key):
    return rb_weights.value(key)


def ceiling(h, law):
    """The ceiling as te_rb_hold_values.txt writes it: base + base x (law factor - 1)."""
    base = w(f"h_base_{h}")
    if law == "unitary":
        factor = w("h_unitary") if h == "rbc" else 0
    else:
        factor = 1
    return max(0, min(100, base + base * (factor - 1)))


class HoldingTest(unittest.TestCase):
    def setUp(self):
        self.values = top_level(HOLD_VALUES)
        self.effects = top_level(EFFECTS)

    def test_each_holding_has_what_the_strength_module_reads(self):
        for h in HOLDINGS:
            for part in ("ceiling_value", "base_price", "base_upkeep", "price_value", "upkeep_value",
                         "unpaid_quarter"):
                with self.subTest(holding=h, part=part):
                    self.assertIn(f"te_pa_{h}_{part}", self.values)
            with self.subTest(holding=h, part="in_conn"):
                self.assertRegex(text(HOLD_VALUES), rf"(?m)^te_pa_{h}_in_conn = 0$")
            with self.subTest(holding=h):
                self.assertIn(f"te_pa_v_{h}", self.values)
                self.assertIn(f"te_pa_st_hidden_{h}", top_level(TRIGGERS))
                self.assertIn(f"te_pa_ct_terms_{h}", self.effects)

    def test_the_terms_add_up_to_the_ceiling(self):
        for h in HOLDINGS:
            with self.subTest(holding=h):
                terms = re.findall(r"T = (\w+)", self.effects[f"te_pa_ct_terms_{h}"])
                # slice c3a: its privileges' term
                self.assertEqual(terms, ["base", "law", "pv"])
                body = bare(self.values[f"te_pa_{h}_ceiling_value"])
                for t in terms:
                    self.assertIn(f"te_pa_ct_{h}_{t}_value", body)

    def test_the_laws_ceilings(self):
        """A unitary lobby holds its Caucus at a third and nothing else; every other law holds all four in full."""
        for h in HOLDINGS:
            for law in LAWS:
                with self.subTest(holding=h, law=law):
                    c = ceiling(h, law)
                    if law == "unitary" and h != "rbc":
                        self.assertEqual(c, 0)
                    elif law == "unitary":
                        self.assertAlmostEqual(c, w("h_base_rbc") * w("h_unitary"))
                        self.assertLess(c, w("h_base_rbc") / 2)
                    else:
                        self.assertEqual(c, w(f"h_base_{h}"))
        unitary = bare(top_level(TRIGGERS)["te_rb_unitary_lobby"])
        for law in ("law_federal_system", "law_devolution", "law_feudal_contracts"):
            self.assertIn(f"has_law = law_type:{law}", unitary)
        self.assertIn("NOR", unitary)

    def test_the_quarter_runs_on_a_bloc_alone(self):
        quarter = bare(top_level(CA_EFFECTS)["te_pa_ca_quarter_one"])
        self.assertRegex(quarter, r"limit = \{ te_rb_is_bloc = yes \}\s*te_rb_quarter = yes")
        turn = bare(top_level(CA_EFFECTS)["te_pa_ca_turn"])
        self.assertRegex(turn, r"limit = \{ te_rb_is_bloc = yes \}\s*te_rb_turn = yes")
        q = bare(self.effects["te_rb_quarter"])
        order = ["te_rb_dvm_write", "te_pa_strength_quarter_start", "te_rb_h_quarter = { H = rba }",
                 "te_pa_st_reserve", "te_rb_buy", "te_rb_trend", "te_rb_lev_write"]
        self.assertEqual([q.index(s) for s in order], sorted(q.index(s) for s in order))
        # a bloc's buying is its own, not the firm's (which reads retrenchment, the regulator and concessions)
        self.assertNotIn("te_pa_strength_buy_quarter", q)

    def test_an_open_holding_is_floored_and_a_shut_one_ends(self):
        body = bare(self.effects["te_rb_h_quarter"])
        self.assertIn("te_pa_$H$_ceiling_value > 0", body)
        self.assertEqual(body.count("te_rb_h_floor"), 4)
        self.assertIn("te_rb_h_end = { H = $H$ }", body)
        end = bare(self.effects["te_rb_h_end"])
        self.assertIn("te_pa_strength_drop_figures = { H = $H$ }", end)
        self.assertIn("te_pa_ct_terms_$H$ = { DO = drop }", end)


class StateModifierTest(unittest.TestCase):
    MODS = {"te_rb_dev_board": ("state_migration_pull_mult", "dev_pull"),
            "te_rb_state_guard": ("state_turmoil_effects_mult", "grd_turmoil")}

    def test_figures_are_the_weights(self):
        mods = top_level(MODIFIERS)
        for mod, (field, key) in self.MODS.items():
            with self.subTest(modifier=mod):
                m = re.search(rf"{field} = (-?[\d.]+)", mods[mod])
                self.assertAlmostEqual(float(m.group(1)), w(key))

    def test_one_refresh_site_removed_first(self):
        for path in ROOT.joinpath("common").rglob("*.txt"):
            src = bare(text(path))
            for mod in self.MODS:
                if not re.search(rf"name\s*=\s*{mod}\b", src):
                    continue
                with self.subTest(modifier=mod, path=path.name):
                    self.assertEqual(path, EFFECTS)
                    body = self.pulse()
                    self.assertLess(body.index(f"MODIFIER = {mod}"), body.index(f"name = {mod}"))

    def pulse(self):
        return top_level(EFFECTS)["te_rb_state_pulse"]

    def test_the_guard_needs_cooperation(self):
        body = bare(top_level(EFFECTS)["te_rb_hold_slot"])
        guard = body[body.index("te_pa_rbg"):]
        self.assertIn("var:te_rb_coop >= te_rb_coop_giveback", body[:body.index("te_rb_grd_m")])
        self.assertIn("te_pa_rbg", guard)

    def test_the_administration_adds_to_cooperation(self):
        coop = bare(top_level(ROOT / "common/script_values/te_rb_values.txt")["te_rb_coop_now"])
        self.assertIn("te_pa_v_rba", coop)
        self.assertAlmostEqual(w("coop_post") + w("coop_stand") + w("coop_griev") + w("coop_adm"), 1)


class LeverageTest(unittest.TestCase):
    TERMS = ("griev", "drag", "aim", "cau", "law", "cmp", "fis", "pv", "dir", "held")

    def test_the_terms_are_written_then_summed(self):
        body = bare(top_level(EFFECTS)["te_rb_lev_write"])
        names = re.findall(r"name = (te_rb_lev\w*)", body)
        self.assertEqual(names, [f"te_rb_lev_{t}" for t in self.TERMS] + ["te_rb_lev"])
        raw = bare(top_level(HOLD_VALUES)["te_rb_lev_raw"])
        for t in self.TERMS[:-1]:
            with self.subTest(term=t):
                self.assertIn(f"var:te_rb_lev_{t}", raw)

    def test_the_laws_rest_and_the_unitary_cap(self):
        self.assertEqual(w("lev_feudal"), 15)
        self.assertLess(w("lev_devolution"), w("lev_feudal"))
        self.assertLessEqual(w("lev_unitary_max"), 100 / 3)
        cap = bare(top_level(HOLD_VALUES)["te_rb_lev_cap"])
        self.assertIn("te_rb_unitary_lobby = yes", cap)
        self.assertIn("te_rb_lev_unitary_max", cap)

    def test_the_page_reads_every_term(self):
        loc = "".join(text(p) for p in ROOT.joinpath("localization/english").glob("*.yml"))
        tt = re.search(r' te_pa_ca_rb_lev_tt:0 "(.*)"', loc).group(1)
        for t in self.TERMS:
            with self.subTest(term=t):
                self.assertIn(f"te_pa_r_rb_lev_{t}", tt)


class AimTest(unittest.TestCase):
    def test_four_aims_each_with_a_score_and_a_ledger_line(self):
        values = top_level(HOLD_VALUES)
        pick = bare(top_level(EFFECTS)["te_rb_aim_pick"])
        for k in range(1, 5):
            with self.subTest(aim=k):
                self.assertIn(f"te_rb_p_aim{k}", values)
                self.assertIn("te_rb_aim_held", values[f"te_rb_s_aim{k}"])
                self.assertIn(f"te_rb_aim_try = {{ K = {k} }}", pick)
                self.assertIn(f"VERB = {759 + k}", pick)

    def test_the_policy_law_reads_traits_not_culture(self):
        law = bare(top_level(HOLD_VALUES)["te_rb_aim_law_value"])
        self.assertIn("var:te_rb_tr1", law)
        for word in ("culture", "religion", "cu:", "rel:"):
            self.assertNotIn(word, law)
            self.assertNotIn(word, bare(top_level(TRIGGERS)["te_rb_aim_law_unmet"]))


class ConceptTest(unittest.TestCase):
    def test_each_has_a_name_and_a_description(self):
        concepts = text(ROOT / "common/game_concepts/extra_concepts.txt")
        loc = "".join(text(p) for p in ROOT.joinpath("localization/english").glob("*.yml"))
        for c in ("leverage", "admin", "devboard", "caucus", "guard"):
            with self.subTest(concept=c):
                self.assertIn(f"concept_te_pa_rb_{c} = {{}}", concepts)
                self.assertIn(f" concept_te_pa_rb_{c}:0 ", loc)
                desc = re.search(rf' concept_te_pa_rb_{c}_desc:0 "(.*)"', loc).group(1)
                self.assertNotRegex(desc, r"(?i)\b(firm|company|we|our|you)\b")


class PageTest(unittest.TestCase):
    def test_the_sections_show_for_a_bloc(self):
        gui = text(GUI)
        for name in ("te_pa_ca_page_rb_lev", "te_pa_ca_page_rb_holdings"):
            with self.subTest(section=name):
                self.assertIn(f"type {name} = flowcontainer", gui)
                self.assertRegex(gui, rf"{name} = \{{\s*visible = \"\[EqualTo_CFixedPoint\( ScriptContainer"
                                      r"\.GetVariableValue\('te_pa_r_ca_type'\), '\(CFixedPoint\)2' \)\]\"")
        for h in HOLDINGS:
            with self.subTest(holding=h):
                self.assertIn(f"ScriptContainer.HasVariable('te_pa_r_{h}')", gui)


if __name__ == "__main__":
    unittest.main()
