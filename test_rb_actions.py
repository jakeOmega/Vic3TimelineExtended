"""Regional Blocs slice (c2): a bloc's verbs and the state's actions (plan docs/superpowers/plans/
2026-12-10-pa-regional-blocs.md § c2). What is pinned:

- Non-Compliance: begun at the bloc's turn only by a defiant bloc (Leverage te_rb_mr_lev, not cooperating, pressing
  an aim, no compact), timed by a month stamp the rule's resume moves; its state mark keeps the name Phase 3 reads
  (te_rb_mr), and its modifier has one refresh site, the slice b state pulse, removed before added;
- the Interstate Compact: two blocs pressing the same law, a Leverage term;
- the three actions and the posture: each a scripted GUI with the row as its one saved scope, never the AI's, valid
  only on a bloc of the player's own country; the AI government acts from the bloc's quarter;
- each stamp is in private_actors_config.CA_MONTH_STAMPS; each ledger code 800-806 has a line.

Run: .venv/bin/python -m pytest test_rb_actions.py -q
"""

import re
import sys
import unittest
from pathlib import Path

from test_rb_blocs import EFFECTS, bare, text, top_level

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "scripts/generators/data"))
sys.path.insert(0, str(ROOT / "scripts/generators"))
import private_actors_config as cfg  # noqa: E402
import rb_weights  # noqa: E402

SGUIS = ROOT / "common/scripted_guis/te_rb_sguis.txt"
TRIGGERS = ROOT / "common/scripted_triggers/te_rb_triggers.txt"
MODIFIERS = ROOT / "common/static_modifiers/extra_modifiers.txt"
STAMPS = ("te_pa_rb_mr_m", "te_pa_rb_fc_m", "te_pa_rb_audit_m")


def w(key):
    return rb_weights.value(key)


class NonComplianceTest(unittest.TestCase):
    def test_it_begins_at_the_turn_on_a_defiant_bloc(self):
        turn = bare(top_level(EFFECTS)["te_rb_turn"])
        self.assertLess(turn.index("te_rb_aim_pick"), turn.index("te_rb_verb"))
        verb = bare(top_level(EFFECTS)["te_rb_verb"])
        begin = verb[verb.index("te_rb_mr_on = no"):]
        for cond in ("te_rb_mr_on = no", "te_rb_fc_on = no", "var:te_rb_lev >= te_rb_mr_lev",
                     "var:te_rb_coop < te_rb_coop_giveback", "te_rb_p_aim_now > 0"):
            with self.subTest(condition=cond):
                self.assertIn(cond, begin)
        self.assertIn("name = te_pa_rb_mr_m value = te_history_month_index", begin)
        self.assertIn("VERB = 800", begin)

    def test_the_state_mark_and_its_modifier(self):
        pulse = top_level(EFFECTS)["te_rb_state_pulse"]
        for mod in ("te_rb_noncompliance", "te_rb_fiscal_compact"):
            with self.subTest(modifier=mod):
                self.assertLess(pulse.index(f"MODIFIER = {mod}"), pulse.index(f"name = {mod}"))
                adders = [p.name for p in ROOT.joinpath("common").rglob("*.txt")
                          if re.search(rf"name\s*=\s*{mod}\b", bare(text(p)))]
                self.assertEqual(adders, ["te_rb_effects.txt"])
        # Phase 3's Criminal Network reads te_rb_mr on the state (plan § After Phase 2): the name is fixed here
        self.assertIn("name = te_rb_mr value = 1", bare(top_level(EFFECTS)["te_rb_hold_slot"]))
        mods = top_level(MODIFIERS)
        self.assertAlmostEqual(float(re.search(r"state_tax_capacity_mult = (-?[\d.]+)",
                                               mods["te_rb_noncompliance"]).group(1)), w("mr_tax"))
        self.assertAlmostEqual(float(re.search(r"state_tax_capacity_mult = (-?[\d.]+)",
                                               mods["te_rb_fiscal_compact"]).group(1)), w("fc_tax"))

    def test_the_stamps_are_moved_at_the_rules_return(self):
        self.assertEqual(cfg.CA_MONTH_STAMPS[:len(STAMPS)], STAMPS)
        triggers = top_level(TRIGGERS)
        for name, stamp in (("te_rb_mr_on", "te_pa_rb_mr_m"), ("te_rb_fc_on", "te_pa_rb_fc_m"),
                            ("te_rb_audited", "te_pa_rb_audit_m")):
            with self.subTest(trigger=name):
                self.assertIn(f"has_variable = {stamp}", triggers[name])


class CompactTest(unittest.TestCase):
    def test_two_blocs_pressing_one_law(self):
        slot = bare(top_level(EFFECTS)["te_rb_cmp_slot"])
        self.assertIn("NOT = { this = scope:te_rb_cmp_me }", slot)
        self.assertIn("var:te_rb_aim_law = scope:te_rb_cmp_me.var:te_rb_aim_law", slot)
        quarter = bare(top_level(EFFECTS)["te_rb_quarter"])
        self.assertLess(quarter.index("te_rb_cmp_check"), quarter.index("te_rb_lev_write"))
        self.assertIn("te_rb_lev_cmp", bare(top_level(EFFECTS)["te_rb_lev_write"]))


class ActionTest(unittest.TestCase):
    ACTIONS = {"audit": "te_rb_sa_audit", "compact": "te_rb_sa_compact", "enforce": "te_rb_sa_enforce"}

    def setUp(self):
        self.sguis = top_level(SGUIS)

    def test_each_is_a_row_scoped_player_button(self):
        names = [f"te_rb_sa_{a}_sgui" for a in self.ACTIONS] + [
            f"te_rb_posture_{p}_sgui" for p in ("favored", "tolerated", "restrained")]
        # slice c3a's grant buttons and c3b's liability buttons share the file (test_rb_grants.py), and step 3's
        # directives (test_rb_directives.py)
        self.assertEqual(sorted(s for s in self.sguis if not s.startswith(("te_rb_pv_", "te_rb_lb_", "te_rb_dir_"))),
                         sorted(names))
        for name in names:
            with self.subTest(sgui=name):
                body = bare(self.sguis[name])
                self.assertIn("saved_scopes = { te_pa_row }", body)
                self.assertIn("ai_is_valid = { always = no }", body)
                self.assertIn("custom_tooltip", body)

    def test_each_checks_the_bloc_is_ours(self):
        triggers = top_level(TRIGGERS)
        self.assertIn("parent = root", bare(triggers["te_rb_act_ours"]))
        for a in self.ACTIONS:
            with self.subTest(action=a):
                self.assertIn("te_rb_act_ours = yes", bare(triggers[f"te_rb_can_{a}"]))
        self.assertIn("te_rb_act_ours = yes", bare(triggers["te_rb_can_posture"]))

    def test_the_ledger_lines(self):
        effects = text(EFFECTS)
        custom = text(ROOT / "common/customizable_localization/te_pa_custom_loc.txt")
        for v in range(800, 807):
            with self.subTest(verb=v):
                self.assertIn(f"VERB = {v}", effects)
                self.assertIn(f"localization_key = te_pa_ledger_verb_{v}", custom)

    def test_enforcement_ends_non_compliance_and_the_ai_acts_from_the_quarter(self):
        enforce = bare(top_level(EFFECTS)["te_rb_sa_enforce"])
        self.assertIn("te_pa_drop = { VAR = te_pa_rb_mr_m }", enforce)
        self.assertNotIn("set_variable", enforce, "a variable written in a button's effect reads unset in its walk")
        ai = bare(top_level(EFFECTS)["te_rb_ai_quarter"])
        self.assertIn("is_ai = yes", ai)
        self.assertIn("authority > te_rb_enf_auth", ai)
        self.assertIn("te_rb_ai_quarter = yes", bare(top_level(EFFECTS)["te_rb_quarter"]))


if __name__ == "__main__":
    unittest.main()
