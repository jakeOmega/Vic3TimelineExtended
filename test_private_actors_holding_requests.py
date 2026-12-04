"""Private Actors, holdings on request (P3 of the play-test notes of 2026-12-03; design
docs/superpowers/specs/2026-12-04-pa-holding-requests-design.md § 3; private_actors.md § Favor, "Holdings on request").

For Favor, the government has one of its firms found a company town (mild), a foundation or a laboratory in one of
its states, or open a concession in a foreign state where its home holds a legal basis for the firm. What is pinned:

- each of the four prices takes the one formula every request shares, on bases the owner asked to keep low
  (§ 9 decision 2), and the worked prices (PriceTest);
- no term reads the posture, which the buttons change for free (§ 3.3), and no rule reads is_ai (NoBypassTest);
- the gates: what the list holds (the firm's own, physical or legal) and what grays a line's button, a reason each
  (GateTest);
- a move: the old holding ends at once with no line of its own, the new one keeps half the old strength, never less
  than the kind's start, and the firm pays half the founding cost (MoveTest);
- an AI government asks rarely, through the buttons' own effect and gates, a foundation or a mild town only (AITest);
- the ledger's seven verbs and two reasons, each with its text and its probe tier (LedgerTest);
- the state card's kinds and the Ask button in What Our Firms Want (GuiTest).

Run: .venv/bin/python -m pytest test_private_actors_holding_requests.py -q
"""

import re
import unittest
from pathlib import Path

from test_private_actors_favor import block, code, flat, loc, numbers, read
from test_private_actors_favor_price import FavorEngine, NEOCAM, country, firm
from test_private_actors_suit import Scope

ROOT = Path(__file__).resolve().parent
HV = "common/script_values/te_pa_hreq_values.txt"
HFX = "common/scripted_effects/te_pa_hreq_effects.txt"
HTR = "common/scripted_triggers/te_pa_hreq_triggers.txt"
FX = "common/scripted_effects/te_pa_favor_effects.txt"
ABROAD = "common/scripted_effects/te_pa_abroad_effects.txt"
SGUIS = "common/scripted_guis/te_pa_sguis.txt"
CUSTOM_LOC = "common/customizable_localization/te_pa_custom_loc.txt"
PROBE = "scripts/generators/gen_ai_probe.py"
STATE_GUI = "gui/te_state_panel_widgets.gui"
PA_GUI = "gui/te_pa_widgets.gui"
REQS = ("htown", "hfound", "hlab", "hcn")
BASES = {"htown": 10, "hfound": 10, "hlab": 12, "hcn": 15}
VERBS = {"htown": (463, 467), "hfound": (464, 468), "hlab": (465, 469), "hcn": (466, 466)}


class Engine(FavorEngine):
    """The favor price test's evaluator, with a saved scope read inside a trigger (scope:X ?= { ... }) and the
    triggers with arguments the prices read stubbed on the firm's values."""

    def one(self, key, op, arg, s):
        if key.startswith("scope:") and op == "?=" and isinstance(arg, list):
            target = self.saved.get(key[6:])
            return target is not None and self.trig(arg, target)
        if key == "te_pa_wait_over":
            return bool(s.values.get("wait_over", 1)) == (op == "=")
        return super().one(key, op, arg, s)


def asked(req, *, wants=False, here=0.0, seat=10.0, incorporated=True, held=0.0, harsh=False, griev=0.0, laws=(),
          lit_here=0.5, lit_low=0.5, wait_over=True, cn_site=0.0, cn_bare=False, cn_n=0, cn_max=1):
    """A firm asked for REQ in a state, every leaf of its terms given: the engine reads the rest from the script."""
    e = Engine()
    f = firm(country(laws))
    st = Scope("state")
    st.values["is_incorporated"] = 1 if incorporated else 0
    st.values["te_pa_gen_cn_site_has"] = 0 if cn_bare else 1
    e.saved["te_pa_fv_inv_st"] = st
    f.values.update({f"te_pa_hr_wants_{req}": 1 if wants else 0, "te_pa_gen_hr_levels_here": here,
                     "te_pa_gen_seat_own_levels": seat, "te_pa_v_griev": griev, "te_pa_hr_lit_here": lit_here,
                     "te_pa_hr_low_lit": lit_low, "wait_over": 1 if wait_over else 0, "te_pa_hr_cn_site": cn_site,
                     "te_pa_v_cn_based_n": cn_n, "te_pa_cn_max_firm": cn_max,
                     "te_pa_v_town": held if req == "htown" else 0, "te_pa_v_found": held if req == "hfound" else 0,
                     "te_pa_v_lab": held if req == "hlab" else 0})
    if harsh:
        f.vars["te_pa_town_harsh"] = 1
    return e, f


class PriceTest(unittest.TestCase):

    def test_the_one_formula(self):
        for req in REQS:
            with self.subTest(request=req):
                self.assertEqual(flat(block(HV, f"te_pa_fv_price_{req}_full")),
                                 f"value = te_pa_fv_{req}_against add = 1 min = te_pa_fv_mult_floor "
                                 f"multiply = te_pa_fv_{req}_base multiply = te_pa_fv_law_factor round = yes")
                self.assertEqual(flat(block(HV, f"te_pa_fv_price_{req}")),
                                 f"value = te_pa_fv_price_{req}_full min = te_pa_fv_price_least "
                                 f"max = te_pa_favor_max")
                self.assertEqual(flat(block(HV, f"te_pa_fv_by_{req}")), f"value = te_pa_fv_price_{req} multiply = -1")
                # Grievance's term, as every request's
                self.assertIn("add = te_pa_fv_griev_against", flat(block(HV, f"te_pa_fv_{req}_against")))
        # the owner's "lower for now" (§ 9 decision 2): the spec's first guesses were 15, 15, 20 and 25
        values = numbers(HV)
        self.assertEqual({req: values[f"te_pa_fv_{req}_base"] for req in REQS}, BASES)

    def test_the_worked_prices(self):
        cases = (
            # a town at its works by a firm seeking Labor Peace: the base
            ("htown", dict(wants=True, here=10), 10),
            # half its works' levels, a goal elsewhere: will 0.5 and site 0.5
            ("htown", dict(here=5), 20),
            # its harsh town moved to a state with none of its buildings, not incorporated:
            # 0.5 + 1 + 0.5 + 0.25 + 0.5 = 2.75, 37.5 rounds up
            ("htown", dict(here=0, held=30, harsh=True, incorporated=False), 38),
            # the same under Neocameralism: 19 (18.75 rounded)
            ("htown", dict(here=0, held=30, harsh=True, incorporated=False, laws=(NEOCAM,)), 19),
            # a foundation by a firm of good Standing: literacy 0.8 of the span, the works 0.3 from its own; the nearer
            ("hfound", dict(here=7, lit_here=0.6, lit_low=0.2), 18),
            # a foundation where the firm would endow one anyway, in the least literate state: the base
            ("hfound", dict(wants=True, here=0, lit_here=0.2, lit_low=0.2), 10),
            # a laboratory by a firm seeking A Technical Lead, away from its works, within its own five years' wait
            ("hlab", dict(wants=True, here=0, wait_over=False), 24),
            # a concession by a firm seeking Cheaper Inputs, a site 0.6 below its best, one over its cap:
            # 1 + 0.6 + 2 x 0.5 = 2.6
            ("hcn", dict(wants=True, cn_site=0.6, cn_n=2, cn_max=1), 39),
            # a bare state at its best site, under its cap: 1.5
            ("hcn", dict(wants=True, cn_bare=True, cn_n=0, cn_max=2), 23),
        )
        for req, kw, price in cases:
            e, f = asked(req, **kw)
            with self.subTest(request=req, terms=kw):
                self.assertEqual(e.ev(f"te_pa_fv_price_{req}", f), price)

    def test_the_works_measure(self):
        e, f = asked("htown", here=0, seat=0)
        self.assertEqual(e.ev("te_pa_hr_works_measure", f), 1)  # a seat with none reads 1
        for here, measure in ((0, 1), (5, 0.5), (10, 0), (25, 0)):
            e, f = asked("htown", here=here, seat=10)
            with self.subTest(here=here):
                self.assertAlmostEqual(e.ev("te_pa_hr_works_measure", f), measure)

    def test_a_concession_site_reads_its_own_search(self):
        site = flat(block(ABROAD, "te_pa_do_open_concession"))
        self.assertIn("if = { limit = { var:te_pa_cn_best > 0 } set_variable = { name = te_pa_cn_best_ord "
                      "value = var:te_pa_cn_best } } remove_variable = te_pa_cn_best", site)
        self.assertIn("te_pa_drop = { VAR = te_pa_cn_best_ord }", flat(block(FX, "te_pa_favor_clear")))
        best = flat(block(HV, "te_pa_hr_cn_best"))
        self.assertTrue(best.startswith("value = te_pa_hr_cn_ref"))
        # a tier-2 site with no soft cap, as te_pa_cn_site_order reads one
        self.assertEqual(numbers(HV)["te_pa_hr_cn_ref"], 2 * 1000 + 100)
        self.assertIn("multiply = te_pa_cn_tier_step add = { value = 100 divide = te_pa_cn_site_factor }",
                      flat(block(HV, "te_pa_hr_cn_order_here")))


class NoBypassTest(unittest.TestCase):

    def test_no_term_reads_the_posture(self):
        """§ 3.3: the posture is free to change, so a price that read it would reward toggling."""
        self.assertNotRegex(code(read(HV)), r"posture|te_pa_favored|te_pa_watched")

    def test_no_rule_reads_is_ai(self):
        for rel in (HV, HFX, HTR):
            with self.subTest(file=rel):
                self.assertNotRegex(code(read(rel)), r"\bis_ai\b")


class GateTest(unittest.TestCase):

    def test_the_list_holds_the_firms_own_gates(self):
        fits = flat(block(HTR, "te_pa_hr_fits"))
        self.assertIn("owner = root", fits)
        self.assertIn("te_pa_hr_fits_$REQ$ = yes", fits)
        self.assertIn("te_pa_gen_hr_levels_here > 0", flat(block(HTR, "te_pa_hr_fits_htown")))
        cn = flat(block(HTR, "te_pa_hr_fits_hcn"))
        for part in ("NOT = { owner = root }", "has_war_with = root", "te_pa_cn_host_closed = { HOME = root }",
                     "NOT = { te_pa_cn_holds_firm = yes }", "te_pa_cn_basis_any = yes"):
            self.assertIn(part, cn)
        open_ = flat(block(FX, "te_pa_fv_inv_list_open"))
        for kind, req in ((2, "htown"), (3, "hfound"), (4, "hlab"), (5, "hcn")):
            self.assertIn(f"AND = {{ root = {{ var:te_pa_hr_k ?= {kind} }} root = {{ te_pa_hr_fits = {{ REQ = {req} }}"
                          f" }} }}", open_)
        self.assertIn("set_variable = { name = te_pa_ih_kind value = root.var:te_pa_hr_k }", open_)

    def test_a_line_gives_a_reason_for_each_gate(self):
        can = flat(block(HTR, "te_pa_hr_can"))
        for key in ("te_pa_hr_fits_$REQ$_tt", "te_pa_hr_not_retrenching_tt", "te_pa_hr_funds_$REQ$_tt",
                    "te_pa_fv_affords_tt"):
            self.assertIn(f"text = {key}", can)
        self.assertIn("te_pa_can_afford = { AMOUNT = te_pa_hr_cost_$REQ$_value }", can)
        self.assertIn("te_pa_fv_affords = { PRICE = te_pa_fv_price_$REQ$ }", can)
        line = flat(block(HTR, "te_pa_hr_can_line"))
        self.assertLess(line.index("te_pa_hr_line_scopes = yes"), line.index("custom_tooltip"))
        self.assertIn("te_pa_fv_owned_ok = yes", line)
        # one town and one foundation a state (§ 3.8's guard against stacking); a free concession slot
        self.assertIn("NOT = { has_variable = te_pa_st_town_str }", flat(block(HTR, "te_pa_hr_state_ok_htown")))
        self.assertIn("NOT = { has_variable = te_pa_st_found_str }", flat(block(HTR, "te_pa_hr_state_ok_hfound")))
        self.assertIn("te_pa_cn_free_slot = yes", flat(block(HTR, "te_pa_hr_state_ok_hcn")))
        sgui = flat(block(SGUIS, "te_pa_hr_sgui"))
        self.assertIn("is_valid = { te_pa_hr_can_line = yes }", sgui)
        self.assertIn("ai_is_valid = { always = no }", sgui)
        for req, (verb, move) in VERBS.items():
            self.assertIn(f"te_pa_hr_req = {{ REQ = {req} VERB = {verb} MOVE = {move} }}", sgui)

    def test_every_key_has_its_text(self):
        strings = loc()
        texts = set(re.findall(r"text = ([\w$]+)", code(read(HTR)) + code(read(HFX))))
        texts |= set(re.findall(r"custom_tooltip = ([\w$]+)", code(read(HFX))))
        keys = set()
        for key in texts:
            keys |= {key.replace("$REQ$", req) for req in REQS} if "$REQ$" in key else {key}
        keys |= {f"te_pa_fv_pay_{req}_tt" for req in REQS}
        keys |= {f"te_pa_hr_t_{part}_{req}_tt" for part in ("base", "will", "cost") for req in REQS}
        for key in sorted(keys):
            if "$" in key:
                continue
            with self.subTest(key=key):
                self.assertIn(key, strings)


class MoveTest(unittest.TestCase):

    def test_kept_strength_and_cost(self):
        values = numbers(HV)
        self.assertEqual((values["te_pa_hr_move_keep"], values["te_pa_hr_move_cost"]), (0.5, 0.5))
        for kind, start in (("town", 10), ("found", 5), ("lab", 5)):
            kept = flat(block(HV, f"te_pa_hr_kept_{kind}"))
            self.assertEqual(kept, f"value = te_pa_v_{kind} multiply = te_pa_hr_move_keep min = te_pa_{kind}_start")
        e, f = asked("htown", held=30)
        self.assertEqual(e.ev("te_pa_hr_kept_town", f), 15)
        e, f = asked("htown", held=12)
        self.assertEqual(e.ev("te_pa_hr_kept_town", f), 10)

    def test_the_firm_pays_first_and_the_old_one_ends_quietly(self):
        for req, use in (("htown", "labor"), ("hfound", "found"), ("hlab", "found"), ("hcn", "abroad")):
            do = flat(block(HFX, f"te_pa_hr_do_{req}"))
            with self.subTest(request=req):
                self.assertIn(f"te_pa_spend_funds = {{ AMOUNT = te_pa_hr_cost_{req}_value USE = {use} }}", do)
                self.assertLess(do.index("te_pa_spend_funds"), do.index("limit = { var:te_pa_spent ?= 1 }"))
                # no ledger line for the old holding's end: the request's own line says "moves"
                self.assertNotIn("te_pa_ledger_add", do)
                self.assertNotIn("_end = {", do)
        town = flat(block(HFX, "te_pa_hr_do_htown"))
        self.assertLess(town.index("te_pa_hr_kept_town"), town.index("te_pa_town_drop = yes"))
        self.assertIn("te_pa_strength_drop = { H = town }", town)
        # requests found mild towns only (§ 9 decision 15): nothing here sets the town harsh
        self.assertNotIn("te_pa_town_harsh value", town)
        req = flat(block(HFX, "te_pa_hr_req"))
        self.assertLess(req.index("te_pa_fv_pay = { REQ = $REQ$ }"), req.index("te_pa_hr_do_$REQ$ = yes"))
        self.assertIn("if = { limit = { var:te_pa_hr_moved ?= 1 } te_pa_fv_req_line = { VERB = $MOVE$ } } "
                      "else = { te_pa_fv_req_line = { VERB = $VERB$ } }", req)


class AITest(unittest.TestCase):

    def test_rarely_and_through_the_buttons_gates(self):
        quarter = flat(block(FX, "te_pa_fv_ai_quarter"))
        self.assertLess(quarter.index("te_pa_fv_ai_inv = yes"), quarter.index("te_pa_hr_ai = yes"))
        ai = flat(block(HFX, "te_pa_hr_ai"))
        self.assertIn("NOT = { exists = scope:te_pa_act_firm }", ai)
        self.assertIn("te_pa_fv_ai_since >= te_pa_fv_ai_calm_months", ai)
        self.assertIn("root = { te_pa_hr_ai_ok = { REQ = hfound } }", ai)
        self.assertIn("root = { te_pa_hr_ai_ok = { REQ = htown } }", ai)
        self.assertIn("te_pa_v_fv >= te_pa_fv_ai_inv_favor", ai)
        self.assertLess(ai.index("value = 464"), ai.index("value = 463"))
        self.assertIn("set_variable = { name = te_pa_ai_fv_last value = te_history_month_index }", ai)
        self.assertNotRegex(ai, r"REQ = h(lab|cn)")
        ok = flat(block(HTR, "te_pa_hr_ai_ok"))
        self.assertIn("te_pa_hr_fits = { REQ = $REQ$ } te_pa_hr_can = { REQ = $REQ$ }", ok)
        self.assertIn("te_pa_wf_ai_breaks = no", flat(block(HTR, "te_pa_hr_ai_town_firm")))


class LedgerTest(unittest.TestCase):

    def test_the_verbs_and_reasons(self):
        strings = loc()
        custom = code(read(CUSTOM_LOC))
        probe = read(PROBE)
        for n in range(463, 470):
            with self.subTest(verb=n):
                self.assertIn(f"trigger = {{ var:te_pa_l_verb ?= {n} }}", custom)
                self.assertIn(f"te_pa_ledger_verb_{n}", strings)
                self.assertIn("te_pa_l_size", strings[f"te_pa_ledger_verb_{n}"])
                self.assertRegex(probe, rf"\n    {n}: \(\"state\", ")
        for n in (463, 464):
            with self.subTest(why=n):
                self.assertIn(f"trigger = {{ var:te_pa_l_why ?= {n} }}", custom)
                self.assertIn(f"te_pa_why_{n}", strings)


class GuiTest(unittest.TestCase):

    def test_the_kinds(self):
        gui = read(STATE_GUI)
        inv = gui[gui.index("type te_state_pa_inv = "):gui.index("type te_state_pa_inv_line = ")]
        for kind in range(1, 6):
            self.assertIn(f"AddScope( 'te_pa_hr_kind', MakeScopeValue( '(CFixedPoint){kind}' ) )", inv)
        # the kind open is grayed, as the mod's other mode choices are
        self.assertEqual(inv.count("enabled = \"[Not( And( State.MakeScope.Var('te_pa_st_ih_shown').IsSet"), 5)
        kind = inv[inv.index("type te_state_pa_kind_button"):]
        self.assertIn("size = { 124 28 }", kind)
        self.assertEqual(4 * 124 + 3 * 4, 508)
        line = gui[gui.index("type te_state_pa_inv_line = "):]
        self.assertIn("datacontext = \"[GetScriptedGui('te_pa_hr_sgui')]\"", line)
        self.assertIn("te_pa_hr_line_moves", line)

    def test_ask_in_what_our_firms_want(self):
        gui = read(PA_GUI)
        firm_line = gui[gui.index("type te_pa_fw_firm_line = widget {"):]
        slot = firm_line[firm_line.index('block "fw_actions" {'):firm_line.index("te_pa_firm_link = {")]
        self.assertIn("size = { 68 24 }", slot)  # 68 + 4 + the arrow's 20 = 92 of the slot's 96
        self.assertIn("InformationPanelBar.OpenStatePanel( State.AccessSelf )", slot)
        self.assertIn("Var('te_pa_r_seat').GetState", slot)
        self.assertIn("Not( GetMetaPlayer.IsObserver )", slot)


if __name__ == "__main__":
    unittest.main()
