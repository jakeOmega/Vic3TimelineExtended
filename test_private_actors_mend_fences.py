"""Private Actors, Favor's Mend Fences (the owner, 2026-12-20, in place of Leave Them Be; docs/systems/mod_systems/
private_actors.md § Favor, "Mend Fences and the loops").

What is pinned here:

- the price: te_pa_fv_mend_base Favor a point of Grievance let go, a point at most a request (the whole of a remainder
  under one), raised by Entrenchment's term, with no laws' discount and no Grievance term, held to 1 and Favor's most;
- no loop pays: the price is at least the revocation shortfall's rate, and for every privilege a grant, its Favor spent
  on Mend Fences and the revocation always end with more Grievance than they began;
- the button: a player's only, the price spent before the Grievance moves, ledger 223, open where private ownership has
  ended, greyed with no Grievance or too little Favor; its surfaces and text.

Run: .venv/bin/python -m pytest test_private_actors_mend_fences.py -q
"""

import functools
import re
import sys
import unittest
from pathlib import Path

import test_private_actors_rivals as rv
from gui_test_helpers import pa_gui

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "scripts" / "generators"))
import gen_ai_probe  # noqa: E402

FV_VA = "common/script_values/te_pa_favor_values.txt"
FV_TR = "common/scripted_triggers/te_pa_favor_triggers.txt"
PV_VA = "common/script_values/te_pa_pv_values.txt"
GEN_VA = "common/script_values/te_pa_gen_values.txt"
SGUIS = "common/scripted_guis/te_pa_sguis.txt"
CUSTOM_LOC = "common/customizable_localization/te_pa_custom_loc.txt"
LOC = "localization/english/te_miscellaneous_l_english.yml"


@functools.lru_cache(maxsize=1)
def script_and_numbers():
    return rv.all_script(), rv.numbers(FV_VA)


def price(griev: float, entr_against: float = 0.0) -> float:
    script, nums = script_and_numbers()
    env = {"te_pa_v_griev": griev, "te_pa_pv_entr_against": entr_against}
    return rv.ev("te_pa_fv_price_mend", env, script, nums)


class PriceTest(unittest.TestCase):
    def test_the_figures(self):
        nums = rv.numbers(FV_VA)
        self.assertEqual((nums["te_pa_fv_mend_base"], nums["te_pa_fv_mend_step"]), (20, 1))
        # (Grievance, Entrenchment's term, price): a point; a remainder; the floor's remainder; an entrenched firm;
        # Favor's most holds
        for griev, entr, want in ((3, 0, 20), (1, 0, 20), (0.4, 0, 8), (0.05, 0, 1), (2, 0.25, 25), (5, 9.0, 100)):
            with self.subTest(griev=griev, entr=entr):
                self.assertEqual(price(griev, entr), want)

    def test_no_laws_discount_and_no_grievance_term(self):
        script, _ = script_and_numbers()
        read = rv.reaches("te_pa_fv_price_mend", script)
        self.assertNotIn("te_pa_fv_law_factor", read)
        self.assertNotIn("te_pa_fv_griev_against", read)
        self.assertIn("te_pa_pv_entr_against", read)
        # nor does its hover print the laws' line (te_pa_fv_cap_tt reads the laws for every other request)
        self.assertNotIn("te_pa_fv_cap_tt", rv.flat(rv.block(SGUIS, "te_pa_fv_mend_sgui")))


class LoopTest(unittest.TestCase):
    """The owner, 2026-12-20: no cycle (grant a privilege for its Favor, mend with it, revoke) may leave the firm with
    less Grievance than before."""

    def test_the_price_is_at_least_the_shortfalls_rate(self):
        # A revocation's Favor the actor can't pay costs te_pa_pv_rv_short_griev Grievance a point. Mending cheaper
        # than that would make emptying Favor before a revocation pay.
        short = rv.numbers(PV_VA)["te_pa_pv_rv_short_griev"]
        self.assertGreaterEqual(price(1) * short, 1)

    def test_grant_mend_revoke_always_ends_worse(self):
        gen = rv.numbers(GEN_VA)
        pv, fv = rv.numbers(PV_VA), rv.numbers(FV_VA)
        short, per_grant = pv["te_pa_pv_rv_short_griev"], pv["te_pa_pv_grant_favor"]
        # the most any grant pays: weight x 10, or the Charter's and Recognition's own 15
        own = max(fv["te_pa_favor_charter"], rv.numbers("common/script_values/te_pa_osa_values.txt")["te_pa_osa_recog_fv"])
        rows = sorted({m.group(1) for m in re.finditer(r"te_pa_gen_pv_(\w+)_rv_griev", " ".join(gen))})
        self.assertGreaterEqual(len(rows), 8)
        for rid in rows:
            pay = max(gen[f"te_pa_gen_pv_{rid}_weight"] * per_grant, own)
            griev, favor = gen[f"te_pa_gen_pv_{rid}_rv_griev"], -gen[f"te_pa_gen_pv_{rid}_rv_favor"]
            # At 0 Favor after mending, the revocation's whole Favor cost is shortfall; tenure and fallout only add.
            net = griev + favor * short - pay / price(1)
            with self.subTest(privilege=rid):
                self.assertGreater(net, 0)


class ButtonTest(unittest.TestCase):
    def test_the_request(self):
        sgui = rv.flat(rv.block(SGUIS, "te_pa_fv_mend_sgui"))
        self.assertIn("ai_is_valid = { always = no }", sgui)
        self.assertIn("is_valid = { te_pa_fv_can_mend_row = yes }", sgui)
        # priced by what it lets go of, so the price is spent before the Grievance moves
        self.assertLess(sgui.index("te_pa_fv_pay = { REQ = mend }"), sgui.index("name = te_pa_griev"))
        self.assertIn("change_variable = { name = te_pa_griev add = te_pa_fv_by_mend_griev } te_pa_griev_tidy = yes", sgui)
        self.assertIn("te_pa_fv_req_line = { VERB = 223 }", sgui)
        row = rv.flat(rv.block(FV_TR, "te_pa_fv_can_mend_row"))
        for need in ("te_pa_sa_row_ours = yes", "text = te_pa_fv_mend_none_tt", "te_pa_v_griev > 0",
                     "te_pa_fv_affords = { PRICE = te_pa_fv_price_mend }"):
            self.assertIn(need, row)
        # it rests on no money of the firm's
        self.assertNotIn("te_pa_fv_owned_ok", row)
        # no AI government asks it
        self.assertNotIn("mend", rv.code(rv.block("common/scripted_effects/te_pa_favor_effects.txt", "te_pa_fv_ai_quarter")))

    def test_its_surfaces_and_text(self):
        self.assertIn("GetScriptedGui('te_pa_fv_mend_sgui')", pa_gui(ROOT))
        self.assertIn("var:te_pa_l_verb ?= 223 }\n\t\tlocalization_key = te_pa_ledger_verb_223", rv.read(CUSTOM_LOC))
        self.assertIn(223, gen_ai_probe.PA_LEDGER)
        lines = dict(re.findall(r'^ (te_pa_\w+):0 "(.*)"$', rv.read(LOC), re.M))
        for key in ("te_pa_fv_mend_btn", "te_pa_fv_mend_btn_tt", "te_pa_fv_mend_t_base_tt", "te_pa_fv_mend_does_tt",
                    "te_pa_fv_mend_none_tt", "te_pa_fv_pay_mend_tt", "te_pa_ledger_verb_223"):
            self.assertIn(key, lines)
        # the price read live, never spelled
        self.assertIn("ScriptValue('te_pa_fv_mend_base')", lines["te_pa_fv_mend_t_base_tt"])
        self.assertNotRegex(lines["te_pa_fv_mend_t_base_tt"], r"\b20\b")


if __name__ == "__main__":
    unittest.main()
