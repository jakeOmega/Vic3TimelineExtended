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
- a move pays no welfare yield, and a firm is asked for one kind at most once in te_pa_hr_wait_months, so moving a
  holding back and forth only loses (worked runs of the effects and the gate: RunTest, WaitTest);
- an AI government asks rarely, through the buttons' own effect and gates, a foundation or a mild town only, of a firm
  with none of that kind, and a town only of a firm whose executive would not break strikes (AITest);
- the ledger's seven verbs and two reasons, each with its text and its probe tier, and no code twice (LedgerTest);
- the state card's kinds and the Ask button in What Our Firms Want (GuiTest);
- a hover figure that reads the request's saved scopes is read through SCOPE, never through GetPlayer.MakeScope, which
  carries none (ScopeReadTest, over all of the Private Actors loc).

Run: .venv/bin/python -m pytest test_private_actors_holding_requests.py -q
"""

import re
import unittest
from pathlib import Path

from test_private_actors_favor import block, code, flat, loc, numbers, read
from test_private_actors_favor_price import FavorEngine, NEOCAM, country, firm
from test_private_actors_suit import Scope
from gui_test_helpers import pa_gui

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
REQS = ("htown", "hfound", "hlab", "hcn")
BASES = {"htown": 10, "hfound": 10, "hlab": 12, "hcn": 15}
VERBS = {"htown": 463, "hfound": 464, "hlab": 465, "hcn": 466}
KINDS = {"htown": "town", "hfound": "found", "hlab": "lab"}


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


class GateEngine(Engine):
    """Engine with the gate's own forms: a reason (custom_tooltip, its text left out), trigger_if, and a scripted
    trigger called with arguments (its body, the arguments put in). te_pa_wait_over is read from its script here."""

    def one(self, key, op, arg, s):
        if key == "custom_tooltip":
            return self.trig([p for p in arg if p[0] != "text"], s)
        if key == "trigger_if":
            limit = next((a for k, _o, a in arg if k == "limit"), [])
            return not self.trig(limit, s) or self.trig([p for p in arg if p[0] != "limit"], s)
        if isinstance(arg, list) and key in self.TRIGGERS and not key.startswith("scope:"):
            return self.trig(self.substitute(self.TRIGGERS[key], {k: a for k, _o, a in arg}), s)
        return super().one(key, op, arg, s)


class RunEngine(Engine):
    """Engine that runs a request's effect: the engine's effects and the helpers outside the request recorded, not run
    (te_pa_spend_funds spends, as the gate ensured it can); a variable set to a saved scope; a variable's scope
    entered (var:X ?= { ... })."""

    STUBS = {"te_pa_spend_funds", "te_pa_strength_drop", "te_pa_strength_drop_figures", "te_pa_town_write_state",
             "te_pa_found_write_state", "te_pa_org_hit", "te_pa_stand_set", "te_pa_strike_ease",
             "add_loyalists_in_state", "add_to_global_variable_list", "te_pa_rec_detach", "te_pa_rec_settle"}

    def __init__(self):
        super().__init__()
        self.calls = []

    def one(self, key, op, arg, s):
        if key == "is_target_in_global_variable_list":
            return True
        return super().one(key, op, arg, s)

    def run(self, pairs, s):
        rest = []
        for pair in pairs:
            key, op, arg = pair
            value = dict((k, a) for k, _o, a in arg) if isinstance(arg, list) else {}
            if key in self.STUBS:
                super().run(rest, s)
                rest = []
                self.calls.append((key, s))
                if key == "te_pa_spend_funds":
                    s.vars["te_pa_spent"] = 1
            elif key.startswith("var:") and op == "?=":
                super().run(rest, s)
                rest = []
                target = s.vars.get(key[4:])
                if isinstance(target, Scope):
                    self.run(arg, target)
            elif key == "set_variable" and str(value.get("value", "")).startswith("scope:"):
                super().run(rest, s)
                rest = []
                s.vars[value["name"]] = self.saved[value["value"][6:]]
            else:
                rest.append(pair)
        super().run(rest, s)

    def called(self, name, scope=None):
        return any(k == name and (scope is None or s is scope) for k, s in self.calls)


def run_request(req, held=0.0, harsh=False):
    """The effect of a request for REQ run on a firm, a new state asked; held, the strength of the holding of that kind
    it keeps in an old state (0: none). Returns the engine, the firm, the old state and the new. (The records' detach
    and settle are recorded, not run: test_private_actors_holding_records.py runs them.)"""
    e = RunEngine()
    home = Scope("country")
    f = firm(home)
    old, new = Scope("state"), Scope("state")
    e.saved.update({"te_pa_fv_inv_st": new, "te_pa_home": home})
    kind = {"htown": "town", "hfound": "found", "hlab": "lab"}[req]
    if held:
        f.vars[f"te_pa_{kind}"] = held
        f.vars[f"te_pa_{kind}_state"] = old
        if kind != "lab":
            old.vars[f"te_pa_st_{kind}_str"] = held
        if harsh:
            f.vars["te_pa_town_harsh"] = 1
    e.run(e.EFFECTS[f"te_pa_hr_do_{req}"], f)
    return e, f, old, new


def asked(req, *, wants=False, here=0.0, seat=10.0, incorporated=True, held=0.0, harsh=False, griev=0.0, laws=(),
          lit_here=0.5, lit_low=0.5, wait_over=True, cn_site=0.0, cn_bare=False, cn_n=0, cn_max=1, n=None, cap=1):
    """A firm asked for REQ in a state, every leaf of its terms given: the engine reads the rest from the script. n, the
    count of that kind it holds (te_pa_<h>_n, unset: one where held); cap, its cap of each kind by size."""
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
    f.values.update({"te_pa_rec_max_town": cap, "te_pa_rec_max_found": cap, "te_pa_rec_max_lab": cap})
    if n is not None and req in KINDS:
        f.vars[f"te_pa_{KINDS[req]}_n"] = n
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
            # step 3: a further town, in a state with none of its buildings, not incorporated, by a firm holding two
            # towns against a cap of 1 (two at or above it): 0.5 + 1 + 0.5 + 2 x 0.5 = 3; a harsh town it holds
            # costs nothing more (the move's terms are retired)
            ("htown", dict(here=0, held=30, harsh=True, incorporated=False, n=2), 40),
            # the same under Neocameralism
            ("htown", dict(here=0, held=30, harsh=True, incorporated=False, n=2, laws=(NEOCAM,)), 20),
            # one town held under a cap of 19: no term past the cap, 0.5 + 1 = 1.5
            ("htown", dict(here=0, held=30, cap=19), 25),
            # one held of a save from before the records (no count yet) against a cap of 1: one at the cap, +0.5
            ("htown", dict(here=0, held=30), 30),
            # a foundation by a firm of good Standing: literacy 0.8 of the span, the works 0.3 from its own; the nearer
            ("hfound", dict(here=7, lit_here=0.6, lit_low=0.2), 18),
            # a foundation where the firm would endow one anyway, in the least literate state: the base
            ("hfound", dict(wants=True, here=0, lit_here=0.2, lit_low=0.2), 10),
            # a laboratory by a firm seeking A Technical Lead, away from its works, within its own five years' wait
            ("hlab", dict(wants=True, here=0, wait_over=False), 24),
            # its eighth laboratory against a cap of 7, its wait over: 1 + site 0.5 + 2 x 0.5 = 2.5 x 12
            ("hlab", dict(wants=True, here=0, held=40, n=8, cap=7), 30),
            # a foundation where it would endow one, its third under a cap of 19: the base
            ("hfound", dict(wants=True, here=0, lit_here=0.2, lit_low=0.2, held=30, n=2, cap=19), 10),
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
        for req, verb in VERBS.items():
            self.assertIn(f"te_pa_hr_req = {{ REQ = {req} VERB = {verb} }}", sgui)
        # step 3: a laboratory not where any of its own stands (one a firm a state)
        self.assertIn("NOT = { te_pa_rec_holds_in = { H = lab ST = te_pa_fv_inv_st } }",
                      flat(block(HTR, "te_pa_hr_state_ok_hlab")))

    def test_one_town_and_one_foundation_a_state_whoever_holds_them(self):
        """The review of PR #2385, T8 (R2): the state's own gate, worked rather than read. A town is asked only where no
        town stands, a foundation only where no foundation stands, whichever firm's."""
        e = GateEngine()
        home = country()
        f = firm(home, fv=100)
        e.saved["te_pa_fv_inv_firm"] = f
        for req, var, ok_without in (("htown", "te_pa_st_town_str", True), ("hfound", "te_pa_st_found_str", True)):
            for held, ok in ((None, ok_without), (40, False)):
                with self.subTest(request=req, held=held):
                    st = Scope("state", owner=home)
                    if held is not None:
                        st.vars[var] = held
                    e.saved["te_pa_fv_inv_st"] = st
                    self.assertEqual(e.trig(e.TRIGGERS[f"te_pa_hr_state_ok_{req}"], home), ok)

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


class FurtherRecordTest(unittest.TestCase):
    """Step 3 of the holding requests: a request founds a further record beside any the firm holds (the move of § 3.4,
    which ended the one it held, is retired), at the kind's start, for the full founding cost; past the firm's cap by
    size it is priced, not refused."""

    def test_the_move_is_retired(self):
        for rel in (HV, HFX, HTR, SGUIS, STATE_GUI):
            with self.subTest(file=rel):
                self.assertNotRegex(code(read(rel)), r"te_pa_hr_move|te_pa_hr_kept|te_pa_hr_moved|te_pa_hr_from\b|"
                                                     r"\$MOVE\$|MOVE = |te_pa_hr_line_moves|te_pa_hr_btn_move")
        strings = loc()
        for key in ("te_pa_hr_btn_move", "te_pa_hr_does_htown_move_tt", "te_pa_hr_t_move_harsh_tt",
                    "te_pa_hr_t_move_htown_tt", "te_pa_hr_t_move_hfound_tt", "te_pa_hr_t_move_hlab_tt"):
            with self.subTest(key=key):
                self.assertNotIn(key, strings)

    def test_the_firm_pays_first_and_founds_beside_what_it_holds(self):
        for req, use in (("htown", "labor"), ("hfound", "found"), ("hlab", "found"), ("hcn", "abroad")):
            do = flat(block(HFX, "te_pa_hr_do_htown" if req == "htown" else f"te_pa_hr_do_{req}"))
            with self.subTest(request=req):
                self.assertIn(f"te_pa_spend_funds = {{ AMOUNT = te_pa_hr_cost_{req}_value USE = {use} }}", do)
                self.assertLess(do.index("te_pa_spend_funds"), do.index("limit = { var:te_pa_spent ?= 1 }"))
                self.assertNotIn("te_pa_ledger_add", do)
                self.assertNotIn("_end = {", do)
                if req in KINDS:
                    kind = KINDS[req]
                    # the loaded record set aside before the new one's figures are written, and the strongest loaded
                    # after (te_pa_holding_records' founding path)
                    self.assertLess(do.index(f"te_pa_rec_detach = {{ H = {kind} }}"),
                                    do.index(f"set_variable = {{ name = te_pa_{kind} value = te_pa_{kind}_start }}"))
                    self.assertGreater(do.index(f"te_pa_rec_settle = {{ H = {kind} }}"),
                                       do.index(f"name = te_pa_{kind}_state value = scope:te_pa_fv_inv_st"))
                    # the full founding cost, whatever it holds
                    self.assertNotIn("if", flat(block(HV, f"te_pa_hr_cost_{req}_value")))
        town = flat(block(HFX, "te_pa_hr_do_htown"))
        # requests found mild towns only (§ 9 decision 15): nothing here sets the town harsh
        self.assertNotIn("te_pa_town_harsh value", town)
        req = flat(block(HFX, "te_pa_hr_req"))
        self.assertLess(req.index("te_pa_fv_pay = { REQ = $REQ$ }"), req.index("te_pa_hr_do_$REQ$ = yes"))
        self.assertIn("te_pa_fv_req_line = { VERB = $VERB$ }", req)
        # the town's founding runs behind its one line of tooltip
        self.assertTrue(town.startswith("custom_tooltip = { text = te_pa_hr_does_htown_tt "), town)
        self.assertIn("te_pa_spend_funds = { AMOUNT = te_pa_hr_cost_htown_value", town)

    def test_past_the_cap_each_one_at_or_above_it_costs_half_the_base(self):
        self.assertEqual(numbers(HV)["te_pa_hr_rec_over"], 0.5)
        for req, kind in KINDS.items():
            with self.subTest(request=req):
                self.assertEqual(flat(block(HV, f"te_pa_hr_over_{req}_n")),
                                 f"value = te_pa_hr_n_{req} subtract = te_pa_rec_max_{kind} add = 1 min = 0")
                self.assertIn(f"add = {{ value = te_pa_hr_over_{req}_n multiply = te_pa_hr_rec_over }}",
                              flat(block(HV, f"te_pa_fv_{req}_against")))
                self.assertIn(f"te_pa_hr_t_over_{req}_tt", flat(block(HFX, f"te_pa_hr_terms_{req}")))
        for held, n, cap, over in ((0, None, 1, 0), (30, None, 1, 1), (30, 1, 3, 0), (30, 3, 3, 1), (30, 5, 3, 3)):
            e, f = asked("hfound", held=held, n=n, cap=cap)
            with self.subTest(held=held, n=n, cap=cap):
                self.assertEqual(e.ev("te_pa_hr_over_hfound_n", f), over)


class RunTest(unittest.TestCase):
    """The request's effect run (RunEngine): a new holding, and (step 3) a further one beside one the firm holds."""

    YIELD = ("add_loyalists_in_state", "te_pa_stand_set", "te_pa_strike_ease", "te_pa_org_hit")

    def test_a_new_town_pays_the_welfare_yield(self):
        e, f, _old, new = run_request("htown")
        self.assertTrue(e.called("te_pa_spend_funds", f))
        self.assertTrue(e.called("add_loyalists_in_state", new), "loyalists in the asked state")
        for name in self.YIELD:
            self.assertTrue(e.called(name), name)
        self.assertEqual(f.vars["te_pa_town"], 10)
        self.assertIs(f.vars["te_pa_town_state"], new)
        self.assertNotIn("te_pa_town_harsh", f.vars)

    def test_a_further_one_leaves_the_one_it_holds(self):
        """Step 3: a request beside a town, foundation or laboratory the firm holds founds a further one; the one it
        holds stands (its state's record untouched), the loaded record is set aside first and the strongest loaded
        after, and a further town pays the welfare's yield as a first one does."""
        for req, kind, start in (("htown", "town", 10), ("hfound", "found", 5), ("hlab", "lab", 5)):
            e, f, old, new = run_request(req, held=30, harsh=req == "htown")
            with self.subTest(request=req):
                if kind != "lab":
                    self.assertEqual(old.vars[f"te_pa_st_{kind}_str"], 30, "the one it holds ended")
                self.assertEqual(f.vars[f"te_pa_{kind}"], start)
                self.assertIs(f.vars[f"te_pa_{kind}_state"], new)
                calls = [k for k, _s in e.calls]
                self.assertLess(calls.index("te_pa_spend_funds"), calls.index("te_pa_rec_detach"))
                self.assertLess(calls.index("te_pa_rec_detach"), calls.index("te_pa_rec_settle"))
                if kind != "lab":
                    self.assertLess(calls.index("te_pa_rec_detach"), calls.index(f"te_pa_{kind}_write_state"))
        e, f, _old, _new = run_request("htown", held=30)
        for name in self.YIELD:
            self.assertTrue(e.called(name), f"a further town pays {name}")

    def test_the_funds_gate_and_the_spend_test_the_same_thing(self):
        """The request charges Favor before the Funds spend (te_pa_hr_req), which is sound only while the gate's
        te_pa_can_afford and te_pa_spend_funds's own test agree, on the same amount."""
        afford = flat(block("common/scripted_triggers/te_pa_trust_triggers.txt", "te_pa_can_afford"))
        spend = flat(block("common/scripted_effects/te_pa_trust_effects.txt", "te_pa_spend_funds"))
        self.assertTrue(spend.startswith("set_variable = { name = te_pa_spend_amt value = $AMOUNT$ } if = { limit = { "))
        limit = spend[spend.index("limit = { ") + len("limit = { "):spend.index(" }", spend.index("limit = { "))]
        self.assertEqual(limit.replace("var:te_pa_spend_amt", "$AMOUNT$"), afford)
        can = flat(block(HTR, "te_pa_hr_can"))
        self.assertIn("te_pa_can_afford = { AMOUNT = te_pa_hr_cost_$REQ$_value }", can)
        for req in REQS:
            body = flat(block(HFX, "te_pa_hr_do_htown" if req == "htown" else f"te_pa_hr_do_{req}"))
            with self.subTest(request=req):
                self.assertIn(f"te_pa_spend_funds = {{ AMOUNT = te_pa_hr_cost_{req}_value ", body)


class WaitTest(unittest.TestCase):
    """A firm asked for one kind is not asked for it again for te_pa_hr_wait_months (te_pa_hr_<req>_until): the gate
    every request and an AI government's ask pass (te_pa_hr_can), worked; the stamp; its clear and its resume."""

    MONTH = 22000

    def gate(self, req, until=None, fits=True):
        e = GateEngine(te_history_month_index=self.MONTH)
        home = country()
        f = firm(home, fv=100)
        f.values.update({"te_pa_retrenching": 0, f"te_pa_hr_cost_{req}_value": 10, "te_pa_v_funds": 100,
                         f"te_pa_fv_price_{req}": 20})
        e.overrides.update({f"te_pa_hr_fits_{req}": 1 if fits else 0, f"te_pa_hr_state_ok_{req}": 1})
        if until is not None:
            f.vars[f"te_pa_hr_{req}_until"] = until
        e.saved["te_pa_fv_inv_firm"] = f
        body = e.substitute(e.TRIGGERS["te_pa_hr_can"], {"REQ": req})
        return e.trig(body, home)

    def test_the_gate(self):
        self.assertEqual(numbers(HV)["te_pa_hr_wait_months"], 12)
        for req in REQS:
            with self.subTest(request=req):
                self.assertTrue(self.gate(req))  # never asked
                self.assertFalse(self.gate(req, until=self.MONTH + 5))  # asked seven months ago
                self.assertTrue(self.gate(req, until=self.MONTH))  # asked a year ago
                # the click-time recheck of the list's own gate (a firm that no longer fits is refused)
                self.assertFalse(self.gate(req, fits=False))

    def test_the_stamp_its_reason_its_clear_and_its_resume(self):
        req = flat(block(HFX, "te_pa_hr_req"))
        self.assertLess(req.index("te_pa_hr_do_$REQ$ = yes"),
                        req.index("set_variable = { name = te_pa_hr_$REQ$_until value = te_pa_hr_wait_until }"))
        self.assertEqual(flat(block(HV, "te_pa_hr_wait_until")),
                         "value = te_history_month_index add = te_pa_hr_wait_months")
        can = flat(block(HTR, "te_pa_hr_can"))
        self.assertIn("trigger_if = { limit = { scope:te_pa_fv_inv_firm ?= { NOT = { te_pa_wait_over = { VAR = "
                      "te_pa_hr_$REQ$_until } } } } custom_tooltip = { text = te_pa_hr_wait_$REQ$_tt always = no } }",
                      can)
        strings = loc()
        clear = flat(block(FX, "te_pa_favor_clear"))
        resume = flat(block(FX, "te_pa_favor_resume"))
        for r in REQS:
            with self.subTest(request=r):
                self.assertIn(f"te_pa_hr_wait_left_{r}", strings[f"te_pa_hr_wait_{r}_tt"])
                self.assertIn(f"has_variable = te_pa_hr_{r}_until", flat(block(HV, f"te_pa_hr_wait_left_{r}")))
                self.assertIn(f"te_pa_drop = {{ VAR = te_pa_hr_{r}_until }}", clear)
                self.assertIn(f"te_pa_month_shift = {{ VAR = te_pa_hr_{r}_until }}", resume)


class AITest(unittest.TestCase):

    def test_rarely_and_through_the_buttons_gates(self):
        quarter = flat(block(FX, "te_pa_fv_ai_quarter"))
        self.assertLess(quarter.index("te_pa_fv_ai_inv = yes"), quarter.index("te_pa_hr_ai = yes"))
        ai = flat(block(HFX, "te_pa_hr_ai"))
        self.assertIn("NOT = { exists = scope:te_pa_act_firm }", ai)
        self.assertIn("te_pa_fv_ai_since >= te_pa_fv_ai_calm_months", ai)
        self.assertIn("root = { te_pa_hr_ai_ok = { REQ = hfound } }", ai)
        self.assertIn("root = { te_pa_hr_ai_ok = { REQ = htown } }", ai)
        # both firm limits of each branch read the firm's own test
        self.assertEqual(ai.count("te_pa_hr_ai_found_firm = yes root = { te_pa_hr_ai_ok = { REQ = hfound } }"), 2)
        self.assertEqual(ai.count("te_pa_hr_ai_town_firm = yes root = { te_pa_hr_ai_ok = { REQ = htown } }"), 2)
        self.assertLess(ai.index("value = 464"), ai.index("value = 463"))
        self.assertIn("set_variable = { name = te_pa_ai_fv_last value = te_history_month_index }", ai)
        self.assertNotRegex(ai, r"REQ = h(lab|cn)")
        ok = flat(block(HTR, "te_pa_hr_ai_ok"))
        self.assertIn("te_pa_hr_fits = { REQ = $REQ$ } te_pa_hr_can = { REQ = $REQ$ }", ok)

    def test_it_asks_only_firms_that_hold_none_of_the_kind(self):
        """The review of step 3 (D3): an ask founds a holding of a firm that holds none of the kind, Stage A's rule,
        whatever its cap by size (each ask costs the firm a full founding cost, and "under its cap" would have the
        same most-Favored firm asked year after year; its further ones come from its own verbs). Finding 6 of the
        first review: a town only of a firm whose executive would not break strikes, as the large firm diversifying
        reads it, since an open strikebreaking turns its town harsh."""
        e = GateEngine()
        for fv, found, n, cap, ok in ((50, 0, None, 1, True), (50, 20, None, 1, False), (50, 20, None, 3, False),
                                      (50, 20, 3, 3, False), (50, 20, 2, 3, False), (50, 0, None, 7, True),
                                      (40, 0, None, 1, False), (45, 0, None, 1, True)):
            f = firm(country(), fv=fv)
            f.values.update({"te_pa_v_found": found, "te_pa_rec_max_found": cap})
            if n is not None:
                f.vars["te_pa_found_n"] = n
            with self.subTest(favor=fv, foundation=found, n=n, cap=cap):
                self.assertEqual(e.trig(e.TRIGGERS["te_pa_hr_ai_found_firm"], f), ok)
        for town, n, cap, patern, sb_open, ok in ((0, None, 1, 0.2, 1, True), (0, None, 1, -0.3, 0, True),
                                                   (0, None, 1, -0.3, 1, False), (25, None, 1, 0.2, 0, False),
                                                   (25, None, 4, 0.2, 0, False), (25, 2, 4, 0.2, 0, False),
                                                   (10, None, 4, 0.0, 1, False), (0, None, 19, 0.0, 1, True)):
            f = firm(country())
            f.values.update({"te_pa_v_town": town, "te_pa_v_patern": patern, "te_pa_rec_max_town": cap,
                             "te_pa_can_strikebreak_but_money": sb_open})
            if n is not None:
                f.vars["te_pa_town_n"] = n
            with self.subTest(town=town, n=n, cap=cap, paternalism=patern, strikebreaking_open=sb_open):
                self.assertEqual(e.trig(e.TRIGGERS["te_pa_hr_ai_town_firm"], f), ok)
        for name in ("te_pa_hr_ai_found_firm", "te_pa_hr_ai_town_firm"):
            self.assertNotIn("is_ai", flat(block(HTR, name)))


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

    def test_no_code_twice(self):
        """PA_LEDGER is a dict literal, so a second row for a code would overwrite the first without a word; and a
        second plain branch for a code in the line's custom loc would never be read. (P2 and P3 took 460 to 469 from
        the organizations' block, which kept 450 to 459.)"""
        probe = read(PROBE)
        table = probe[probe.index("\nPA_LEDGER = {"):]
        table = table[:table.index("\n}\n")]
        codes = re.findall(r"(?m)^\s+(\d+):", table)
        self.assertGreater(len(codes), 250)
        self.assertEqual(sorted(c for c in set(codes) if codes.count(c) > 1), [])
        custom = code(read(CUSTOM_LOC))
        line = custom[custom.index("te_pa_ledger_line = {"):]
        line = line[:line.index("\n}\n")]
        plain = re.findall(r"trigger = \{ var:te_pa_l_verb \?= (\d+) \}", line)
        self.assertGreater(len(plain), 250)
        self.assertEqual(sorted(c for c in set(plain) if plain.count(c) > 1), [])
        self.assertIn("if 450 <= code <= 459]", probe)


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
        # the holding kinds show only while the requests are on (te_pa_hr_sgui's is_shown); Invest while its own is
        self.assertEqual(inv.count("visible = \"[GreaterThan_CFixedPoint( GetPlayer.MakeScope.ScriptValue('te_pa_hr_on'), "
                                   "'(CFixedPoint)0' )]\""), 4)
        self.assertEqual(inv.count("GetPlayer.MakeScope.ScriptValue('te_pa_fv_inv_on')"), 1)
        line = gui[gui.index("type te_state_pa_inv_line = "):]
        self.assertIn("datacontext = \"[GetScriptedGui('te_pa_hr_sgui')]\"", line)
        # step 3: one label, the move's "Move It Here" retired
        self.assertNotIn("te_pa_hr_line_moves", line)
        self.assertIn('text = "te_pa_hr_btn_new"', line)

    def test_no_ask_in_what_our_actors_want(self):
        # the owner's final polish of 2026-12-13: the "Ask" button only opened the works' state, so it went; the
        # state card's Ask a Firm section is where a holding is asked for
        gui = pa_gui(ROOT)
        firm_line = gui[gui.index("type te_pa_fw_firm_line = widget {"):]
        firm_line = firm_line[:firm_line.index("\n\ttype ")]
        self.assertNotIn("OpenStatePanel", firm_line)
        self.assertNotIn("te_pa_fw_ask_works", firm_line)


# ---------------------------------------------------------------------------------------------------------------------
# The lint: a hover's figure read through GetPlayer.MakeScope sees no saved scope
# ---------------------------------------------------------------------------------------------------------------------

# The keys of a script value's body that keep its scope: anything else with a block is a scope change.
SCOPE_KEEPING = {"value", "add", "subtract", "multiply", "divide", "min", "max", "if", "else_if", "else", "limit",
                 "AND", "OR", "NOT", "NOR", "NAND", "round", "floor", "ceiling", "modulo", "save_temporary_value_as",
                 "fixed_range", "integer_range", "desc", "trigger_if", "trigger_else", "trigger_else_if"}
GP_READ = re.compile(r"GetPlayer\.MakeScope\.ScriptValue\('([^']+)'\)")


def script_values(root: Path = ROOT):
    """{name: (body, the comment lines straight above it)} for every top-level script value of the mod."""
    out, braces = {}, re.compile(r"[{}]")
    for path in sorted((root / "common" / "script_values").glob("*.txt")):
        text = path.read_text(encoding="utf-8-sig")
        lines = text.split("\n")
        at = line = 0      # the last name's place, and the line it is on
        for m in re.finditer(r"(?m)^(\w+)\s*=\s*", text):
            i = m.end()
            if text[i:i + 1] == "{":
                depth = 0
                for brace in braces.finditer(text, i):
                    depth += 1 if brace.group() == "{" else -1
                    if depth == 0:
                        break
                j = brace.end()
                body = text[i:j]
            else:
                body = text[i:text.find("\n", i)]
            line += text.count("\n", at, m.start())
            at, n = m.start(), line - 1
            above = []
            while n >= 0 and lines[n].startswith("#"):
                above.insert(0, lines[n])
                n -= 1
            out[m.group(1)] = (code(body), " ".join(above))
    return out


def own_scope(body: str) -> str:
    """A body with every block that changes scope taken out (what is read in the value's own scope)."""
    out, i = [], 0
    pattern = re.compile(r"([\w:.$@]+)\s*\??=\s*\{")
    while True:
        m = pattern.search(body, i)
        if not m:
            out.append(body[i:])
            return "".join(out)
        out.append(body[i:m.start()])
        depth, j = 1, m.end()
        while depth:
            depth += {"{": 1, "}": -1}.get(body[j], 0)
            j += 1
        if m.group(1) in SCOPE_KEEPING:
            out.append(f"{m.group(1)} = {{ {own_scope(body[m.end():j - 1])} }}")
        i = j


def reads_saved_scope(values: dict, name: str, seen: set) -> bool:
    """The value, or one it reads anywhere in its body, reads a saved scope (the review's gp_scope.py)."""
    if name in seen or name not in values:
        return False
    seen.add(name)
    body = values[name][0]
    if "scope:" in body:
        return True
    return any(reads_saved_scope(values, t, seen) for t in re.findall(r"\b(te_\w+)\b", body) if t != name)


def reads_company(values: dict, name: str, seen: set):
    """The first value, this one or one read in its own scope, written as a company's (a block under a comment that
    says "Company scope"): read on the player's country it reads the country's variables, not the firm's."""
    if name in seen or name not in values:
        return None
    seen.add(name)
    body, above = values[name]
    if (body.startswith("{") and re.search(r"\bCompany scope\b", above, re.I)
            and not re.search(r"\b(Country|State|Container) scope\b", above, re.I)):
        return name
    for t in re.findall(r"\b(te_\w+)\b", own_scope(body[1:-1] if body.startswith("{") else body)):
        if t != name:
            found = reads_company(values, t, seen)
            if found:
                return found
    return None


def gp_findings(texts: dict, values: dict) -> list:
    out = []
    for key, text in sorted(texts.items()):
        if "pa_" not in key:
            continue
        for name in GP_READ.findall(text):
            if reads_saved_scope(values, name, set()):
                out.append((key, name, "a saved scope"))
            else:
                company = reads_company(values, name, set())
                if company:
                    out.append((key, name, f"a company's value ({company})"))
    return out


class ScopeReadTest(unittest.TestCase):
    """The review of 2026-12-04, finding 1: fourteen of the requests' hover figures read
    GetPlayer.MakeScope.ScriptValue('te_pa_hr_act_*'), whose values read scope:te_pa_act_firm. A fresh MakeScope
    carries no saved scope, so each read 0 in game ("a mild company town there, at 0 strength"); and the foundation's
    will line read te_pa_found_stand_line, a company value, on the country (always 60). The mod's form is
    SCOPE.ScriptValue, which sees the request's saved scopes. This fails on a GetPlayer read, in any Private Actors
    key, of a value that reads a saved scope anywhere in its body, or that is (or reads in its own scope) a value
    written as a company's: a block under a "Company scope" comment. A value under no such comment is not seen, so a
    company value written without one escapes; the PA files write the comment."""

    @classmethod
    def setUpClass(cls):
        cls.values = script_values()
        cls.texts = loc()

    def test_no_pa_key_reads_a_saved_scope_or_a_firm_through_the_player(self):
        self.assertEqual(gp_findings(self.texts, self.values), [])

    def test_the_rule_finds_what_the_review_found(self):
        planted = {
            "te_pa_hr_does_htown_tt": "at [GetPlayer.MakeScope.ScriptValue('te_pa_hr_act_n_htown')|0]",
            "te_pa_hr_t_will_hfound_tt": "is [GetPlayer.MakeScope.ScriptValue('te_pa_found_stand_line')|0]",
            # a constant under a company comment, a country value, a constant: none is a finding
            "te_pa_how_abroad": "[GetPlayer.MakeScope.ScriptValue('te_pa_cn_cap_step_share')|%1]",
            "te_pa_move_x_tt": "[GetPlayer.MakeScope.ScriptValue('te_pa_v_move_months')|0]",
            "te_pa_hr_t_base_htown_tt": "[GetPlayer.MakeScope.ScriptValue('te_pa_fv_htown_base')|0]",
            # not a Private Actors key
            "te_other_tt": "[GetPlayer.MakeScope.ScriptValue('te_pa_hr_act_n_htown')|0]",
        }
        self.assertEqual(gp_findings(planted, self.values), [
            ("te_pa_hr_does_htown_tt", "te_pa_hr_act_n_htown", "a saved scope"),
            ("te_pa_hr_t_will_hfound_tt", "te_pa_found_stand_line", "a company's value (te_pa_found_stand_line)"),
        ])

    def test_the_requests_read_their_figures_through_scope(self):
        strings = self.texts
        self.assertIn("SCOPE.ScriptValue('te_pa_hr_act_stand_line')", strings["te_pa_hr_t_will_hfound_tt"])
        self.assertEqual(flat(block(HV, "te_pa_hr_act_stand_line")),
                         "value = 0 scope:te_pa_act_firm ?= { add = te_pa_found_stand_line }")
        reads = [name for key, text in strings.items() if key.startswith("te_pa_hr_")
                 for name in re.findall(r"SCOPE\.ScriptValue\('(te_pa_hr_act_\w+)'\)", text)]
        self.assertGreaterEqual(len(reads), 19)


if __name__ == "__main__":
    unittest.main()
