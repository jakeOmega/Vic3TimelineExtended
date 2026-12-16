"""Private Actors organizations, slice A1b: the state's actions' arithmetic
(docs/superpowers/specs/2026-12-01-pa-organizations-design.md § 10.2, § 10.5, § 15).

Each value is evaluated from the script (te_pa_osa_values.txt and the values it reads, by test_pa_org's evaluator)
and held to a Python model written from the design's own figures, so a builder of slice A2 who moves a term, a bound
or a branch hears of it here. Pinned:

- the organization's exposure chance (§ 10.5): every police, internal security, speech and privacy law, Home Affairs'
  and the Ministry of Intelligence and Security's level (the owner, 2026-12-04), read as the country's
  country_org_exposure_add (their carriers: test_pa_secrets_laws.py), the action terms and support, held to 0 to 60;
  the speech law as a firm's (the owner, 2026-12-04); a Sweep's roll at +40, at most 100; every law it names exists;
- the three requests' prices (§ 10.2): base x (1 + militancy / 50 + Grievance / 10), never below half the base,
  rounded, 1 to 100, with no firms' law discount;
- the ban's legitimacy (§ 10.5): by the speech law in force each month, for the two years after the ban, none while
  Emergency Measures are in force (a ban made under them costs from the month they end; set and lifted in one month
  they buy nothing), none in the year after a defeated uprising;
- Prosecute's chance (§ 10.5): under each judiciary law at its ceiling, with Connections and support at their
  extremes, held to 5 to 95;
- a Sweep's cuts (§ 10.5): 30 at the start and 10 at the end, x1.5 under Emergency Measures, never below 0, nor
  below the floor of a floored network; the wing is never floored;
- the wing after a conviction: disbanded by a verdict at month M, 0 until M + 60, its seed at the first quarter after
  (te_pa_osa_quarter), never while its uprising or an amnesty's pledge runs;
- the clocks frozen in an uprising (te_pa_osa_month): a case, a Sweep, an inquiry and a pledge run on by the months
  they had left;
- te_pa_org_terms_value (§ 15's formula) at readings covering each term, accepted at 50;
- the AI government's order (§ 15) as a table: its pairing with vanilla's suppression, and for each stage which
  action it takes in each circumstance, the pledge and the authority gates included, and a Sweep's technology (P5 of
  the play-test notes of 2026-12-03: Identification Documents; without it step 4 falls to Emergency Measures or
  Prosecute);
- the AI's posture for an organization (§ 15) by stage and group, with is_in_government tested before
  is_strongest_ig_in_government (which logs a script error on a group outside government), here and in every use in
  common/ and events/.

Run: .venv/bin/python -m pytest test_pa_osa.py -q
"""

import itertools
import json
import math
import re
import unittest
from pathlib import Path

from test_pa_org import Eval, block, items, parse

ROOT = Path(__file__).resolve().parent

OSA_VALUES = "common/script_values/te_pa_osa_values.txt"
OSA_EFFECTS = "common/scripted_effects/te_pa_osa_effects.txt"
OSA_TRIGGERS = "common/scripted_triggers/te_pa_osa_triggers.txt"
ORG_VALUES = "common/script_values/te_pa_org_values.txt"
ORG_TRIGGERS = "common/scripted_triggers/te_pa_org_triggers.txt"
VALUE_FILES = (OSA_VALUES, ORG_VALUES, "common/script_values/te_pa_actions_values.txt",
               "common/script_values/te_pa_favor_values.txt", "common/script_values/te_pa_trust_values.txt",
               # slice B1: the year of public anger's end (te_pa_orgv_v_anger), which a case and a Sweep read
               "common/script_values/te_pa_orgv_b_values.txt",
               # the privileges spec (§ 5.2): Entrenchment's price term (te_pa_pv_entr_against)
               "common/script_values/te_pa_pv_values.txt", "common/script_values/te_pa_spc_values.txt")

_CACHE: dict = {}


def values() -> dict:
    if "values" not in _CACHE:
        merged = {}
        for rel in VALUE_FILES:
            merged.update(parse(rel))
        _CACHE["values"] = merged
    return _CACHE["values"]


def triggers() -> dict:
    if "triggers" not in _CACHE:
        merged = {}
        # A2b: the talks' triggers, which the terms' Demand and recognition terms read
        for rel in (OSA_TRIGGERS, ORG_TRIGGERS, "common/scripted_triggers/te_pa_org_pt_triggers.txt"):
            merged.update(parse(rel))
        _CACHE["triggers"] = merged
    return _CACHE["triggers"]


def effects() -> dict:
    if "effects" not in _CACHE:
        _CACHE["effects"] = parse(OSA_EFFECTS)
    return _CACHE["effects"]


def paradox_round(x: float) -> float:
    return float(math.floor(x + 0.5))


class OsaEval(Eval):
    """test_pa_org's evaluator, with what A1b's values add: `round`, a scope change read in the same readings (the
    organization's country, its seat), `has_law` against a set of laws, `has_decree` as a reading, and a scripted
    trigger not given as a reading evaluated from its body."""

    def __init__(self, env: dict, laws=()):
        # the privileges spec: an organization with no privilege has Entrenchment 0 unless the reading says otherwise
        # and a Criminal Network's Informant Network (Phase 3 step 4a) and a Domestic Investigation add nothing unless
        # the reading says otherwise
        super().__init__(values(), {"te_pa_gen_pv_entr_value": 0, "te_pa_osa_expose_crim_inf_term": 0,
                                   "te_pa_di_org_term": 0, **env})
        self.laws = set(laws)

    def holds(self, limit) -> bool:
        for key, op, v in items(limit):
            if key == "has_law":
                ok = v.split(":", 1)[1] in self.laws
            elif key == "has_decree":
                ok = bool(self.env.get(f"has_decree:{v}", False))
            elif key == "trigger_if":
                # the organization liabilities of 2026-12-09: Assembly and Uniform Restrictions hold a paramilitary's
                # militia to Armed (te_pa_org_open_arm)
                cond = next(x for k, _o, x in items(v) if k == "limit")
                ok = not self.holds(cond) or self.holds([{k: (o, x)} for k, o, x in items(v) if k != "limit"])
            elif isinstance(v, (dict, list)) and key not in ("NOT", "OR", "AND") and key not in triggers():
                ok = self.holds(v)
            elif isinstance(v, (dict, list)) and key in triggers():
                args = ",".join(f"{k}={x}" for k, _o, x in items(v))
                ok = bool(self.env[f"{key}:{args}"])
            elif v in ("yes", "no") and key not in self.env and key in triggers():
                ok = self.holds(triggers()[key][1]) == (v == "yes")
            else:
                ok = super().holds({key: (op, v)})
            if not ok:
                return False
        return True

    def block(self, body, out: float = 0.0) -> float:
        taken = False
        for key, _op, v in items(body):
            if key == "limit":
                continue
            if key == "round":
                out = paradox_round(out)
            elif key in ("owner",) or key.startswith("scope:"):
                out = self.block(v, out)
            elif key in ("if", "else_if", "else"):
                if key == "if":
                    taken = self.holds(next(x for k, _o, x in items(v) if k == "limit"))
                    if taken:
                        out = self.block(v, out)
                elif key == "else_if":
                    if not taken and self.holds(next(x for k, _o, x in items(v) if k == "limit")):
                        taken = True
                        out = self.block(v, out)
                elif not taken:
                    out = self.block(v, out)
            else:
                out = super().block({key: (_op, v)}, out)
        return out

    def value(self, name: str) -> float:
        return self.num(name)


def law_names() -> set:
    """Every law type vanilla (the committed snapshot) and the mod define."""
    if "laws" not in _CACHE:
        names = set()
        snap = ROOT / "vanilla_parsed" / "common" / "laws.json"
        if snap.exists():
            names |= set(json.loads(snap.read_text(encoding="utf-8")))
        for path in (ROOT / "common" / "laws").glob("*.txt"):
            names |= set(parse(str(path.relative_to(ROOT))))
        _CACHE["laws"] = names
    return _CACHE["laws"]


# ---------------------------------------------------------------------------
# Exposure (§ 10.5)
# ---------------------------------------------------------------------------

# The design's figures, law by law (§ 10.5, "Its exposure chance"), each on its law or institution as
# country_org_exposure_add since the owner's script-only types (2026-12-04; test_pa_secrets_laws.py pins the carriers
# to these tables). The speech law runs as a firm's since the owner's note of 2026-12-04 (a free society is no harder
# to watch: "That seems like a privacy law thing"); the design's was Outlawed Dissent +5, Censorship +3, Right of
# Assembly -5, Protected Speech -10 (DESIGN_SPEECH, for the before-and-after test).
POLICE = {"law_no_police": -5, "law_local_police": 0, "law_dedicated_police": 5, "law_militarized_police": 10}
SECURITY = {"law_secret_police": 15, "law_shinsengumi": 15, "law_third_section": 15, "law_okhrana": 15,
            "law_extraordinary_commission": 15, "law_national_guard": 5, "law_no_home_affairs": 0,
            "law_guaranteed_liberties": -10}
SPEECH = {"law_outlawed_dissent": -6, "law_censorship": -3, "law_right_of_assembly": 0, "law_protected_speech": 5}
DESIGN_SPEECH = {"law_outlawed_dissent": 5, "law_censorship": 3, "law_right_of_assembly": -5,
                 "law_protected_speech": -10}
PRIVACY = {"law_intrusive_surveillance": 10, "law_strong_privacy_rights": -10, None: 0}
# A level of investment (Home Affairs, § 10.5; the Ministry of Intelligence and Security, the owner, 2026-12-04:
# secrets "more likely to come out with good intelligence ministries", a first guess).
ORG_PER_LEVEL = {"institution_home_affairs": 3, "institution_ministry_of_intelligence_and_security": 3}


def org_law_sum(laws, ha=0, intel=0) -> float:
    """The country's country_org_exposure_add from the tables: each law in force, and each institution's figure a
    level of investment."""
    out = sum(table.get(law, 0) for table in (POLICE, SECURITY, SPEECH, PRIVACY) for law in laws)
    return out + ORG_PER_LEVEL["institution_home_affairs"] * ha + ORG_PER_LEVEL[
        "institution_ministry_of_intelligence_and_security"] * intel


def expose_model(police, security, speech, privacy, ha=0, inquiry=False, em=False, restrained=False, decree=False,
                 support=0.0, intel=0) -> float:
    out = 10 + POLICE[police] + 3 * ha + 3 * intel + SECURITY[security] + SPEECH[speech] + PRIVACY[privacy]
    out += 30 * inquiry + 20 * em + 10 * restrained + 10 * decree - 30 * support
    return paradox_round(min(60, max(0, out)))


def expose_env(laws=(), ha=0, inquiry=False, em=False, restrained=False, decree=False, support=0.0, intel=0) -> dict:
    env = {"te_history_month_index": 1000, "te_pa_org_home_affairs_level": ha,
           "modifier:country_org_exposure_add": org_law_sum(laws, ha, intel),
           "te_pa_osa_under_inquiry": inquiry,
           "te_pa_osa_em_in_force": em, "te_pa_ma_support_value": support,
           "has_decree:decree_antiterrorism_campaign": decree, "var:te_pa_seat": 1}
    if restrained:
        env["var:te_pa_posture"] = -1
    return env


class ExposureTest(unittest.TestCase):
    def test_every_law_the_chance_names_exists(self):
        known = law_names()
        if len(known) < 50:
            self.skipTest("no law snapshot")
        named = (set(POLICE) | set(SECURITY) | set(SPEECH) | set(PRIVACY)) - {None}
        self.assertEqual(sorted(named - known), [], "a law the exposure chance reads does not exist")

    def test_the_chance_by_every_law_and_term(self):
        terms = [dict(), dict(inquiry=True), dict(em=True, restrained=True), dict(decree=True, ha=5),
                 dict(support=0.4), dict(inquiry=True, em=True, restrained=True, decree=True, ha=5), dict(intel=4),
                 dict(intel=2, ha=3, support=0.2)]
        for police, security, speech, privacy in itertools.product(POLICE, SECURITY, SPEECH, PRIVACY):
            laws = {x for x in (police, security, speech, privacy) if x}
            for t in terms:
                got = OsaEval(expose_env(laws, **t), laws).value("te_pa_org_expose_value")
                want = expose_model(police, security, speech, privacy, **t)
                self.assertEqual(got, want, (police, security, speech, privacy, t))

    def test_the_bounds(self):
        laws = {"law_militarized_police", "law_secret_police", "law_protected_speech", "law_intrusive_surveillance"}
        top = OsaEval(expose_env(laws, ha=5, inquiry=True, em=True, restrained=True, decree=True, intel=5), laws)
        self.assertEqual(top.value("te_pa_org_expose_value"), 60)
        self.assertEqual(top.value("te_pa_org_expose_sweep_value"), 100)
        laws = {"law_no_police", "law_guaranteed_liberties", "law_outlawed_dissent", "law_strong_privacy_rights"}
        bottom = OsaEval(expose_env(laws, support=1.0), laws)
        self.assertEqual(bottom.value("te_pa_org_expose_value"), 0)
        self.assertEqual(bottom.value("te_pa_org_expose_sweep_value"), 40)

    def test_a_sweep_rolls_at_forty_more(self):
        for t in (dict(), dict(inquiry=True), dict(support=0.5)):
            laws = {"law_dedicated_police", "law_censorship"}
            ev = OsaEval(expose_env(laws, **t), laws)
            self.assertEqual(ev.value("te_pa_org_expose_sweep_value"),
                             min(100, ev.value("te_pa_org_expose_value") + 40))


# ---------------------------------------------------------------------------
# The requests' prices (§ 10.2)
# ---------------------------------------------------------------------------

REQUEST_BASE = {"hold": 20, "open": 20, "arms": 30}


def price_model(base, mil, griev, entr=0.0) -> float:
    # the privileges spec (§ 5.2): Entrenchment adds a tenth of itself, as Grievance does
    mult = max(0.5, 1 + mil / 50 + griev / 10 + entr / 10)
    return min(100, max(1, paradox_round(base * mult)))


class PriceTest(unittest.TestCase):
    def test_each_price_from_militancy_and_grievance(self):
        for req, base in REQUEST_BASE.items():
            for mil in range(0, 101, 5):
                for griev in range(0, 11):
                    env = {"te_pa_v_mil": mil, "te_pa_v_griev": griev}
                    got = OsaEval(env).value(f"te_pa_ofv_price_{req}")
                    self.assertEqual(got, price_model(base, mil, griev), (req, mil, griev))
                    self.assertGreaterEqual(got, base / 2)
                    self.assertTrue(1 <= got <= 100)

    def test_entrenchment_dears_each_price(self):
        for req, base in REQUEST_BASE.items():
            for entr in (0, 1, 1.25, 3):  # none rounds from a half, where floats and the engine part
                env = {"te_pa_v_mil": 20, "te_pa_v_griev": 2, "te_pa_gen_pv_entr_value": entr}
                self.assertEqual(OsaEval(env).value(f"te_pa_ofv_price_{req}"), price_model(base, 20, 2, entr),
                                 (req, entr))

    def test_never_below_half_the_base(self):
        # Should a term ever read below 0, the multiplier's floor holds the price at half its base.
        for req, base in REQUEST_BASE.items():
            got = OsaEval({"te_pa_v_mil": 0, "te_pa_v_griev": -20}).value(f"te_pa_ofv_price_{req}")
            self.assertEqual(got, paradox_round(base / 2), req)

    def test_no_firms_law_discount(self):
        # § 10.2 (the owner, § 26 answer 11): an organization's price takes no country_firm_favor_price_mult.
        for req in REQUEST_BASE:
            for name in (f"te_pa_ofv_price_{req}", "te_pa_ofv_mult", "te_pa_ofv_against"):
                self.assertNotIn("te_pa_fv_law_factor", block(OSA_VALUES, name), name)


# ---------------------------------------------------------------------------
# The ban's legitimacy (§ 10.5)
# ---------------------------------------------------------------------------

BAN_EACH = {"law_outlawed_dissent": 0, "law_censorship": 3, "law_right_of_assembly": 8, "law_protected_speech": 15}


def em_in_force(month, em_set, em_lifted) -> bool:
    """Emergency Measures set at em_set and lifted at em_lifted (the variable gone that month): in force from the
    month after they are set (§ 10.5)."""
    return em_set is not None and em_set < month and (em_lifted is None or month < em_lifted)


def ban_cost_model(month, banned, law, em_set=None, em_lifted=None, free=False) -> float:
    if free or em_in_force(month, em_set, em_lifted) or not (banned <= month < banned + 24):
        return 0
    return BAN_EACH[law]


def costing_limit() -> dict:
    """bans_costing's walk: its outer limit (the country) and the walk's limit (a movement)."""
    body = values()["te_pa_osa_bans_costing"][1]
    branch = next(v for k, _o, v in items(body) if k == "if")
    outer = next(v for k, _o, v in items(branch) if k == "limit")
    walk = next(v for k, _o, v in items(branch) if k == "every_political_movement")
    return outer, next(v for k, _o, v in items(walk) if k == "limit")


def ban_cost_script(month, banned, law, em_set=None, em_lifted=None, free=False) -> float:
    env = {"te_history_month_index": month, "var:te_pa_init": 1, "te_pa_is_ma": True, "te_pa_gen_org_built": True}
    if month >= banned:
        env["var:te_pa_org_banned"] = banned
    if em_set is not None and (em_lifted is None or month < em_lifted):
        env["var:te_pa_c_emergency"] = em_set
    if free:
        env["var:te_pa_org_ban_free"] = 1
    ev = OsaEval(env, {law})
    outer, walk = costing_limit()
    count = 1 if ev.holds(outer) and ev.holds(walk) else 0
    return count * ev.value("te_pa_osa_ban_legit_each")


class BanLegitimacyTest(unittest.TestCase):
    def run_case(self, banned, law_at, **kw):
        months = range(banned - 2, banned + 30)
        got = [ban_cost_script(m, banned, law_at(m), **kw) for m in months]
        want = [ban_cost_model(m, banned, law_at(m), **kw) for m in months]
        self.assertEqual(got, want, kw)
        return sum(got)

    def test_by_speech_law_over_two_years(self):
        for law, each in BAN_EACH.items():
            self.assertEqual(self.run_case(100, lambda m, law=law: law), 24 * each, law)

    def test_the_law_in_force_each_month(self):
        # Banned under Outlawed Dissent, free; Protected Speech enacted a year on costs its 15 for the year left.
        total = self.run_case(100, lambda m: "law_outlawed_dissent" if m < 112 else "law_protected_speech")
        self.assertEqual(total, 12 * 15)

    def test_a_ban_made_under_emergency_measures(self):
        # Set at 100, in force 101 to 105, lifted at 106: a ban made at 101 costs from 106 to its two years' end.
        total = self.run_case(101, lambda m: "law_right_of_assembly", em_set=100, em_lifted=106)
        self.assertEqual(total, (125 - 106) * 8)

    def test_set_and_lifted_in_one_month_buys_nothing(self):
        total = self.run_case(100, lambda m: "law_protected_speech", em_set=100, em_lifted=100)
        self.assertEqual(total, 24 * 15)

    def test_none_in_the_year_after_a_defeat(self):
        self.assertEqual(self.run_case(100, lambda m: "law_protected_speech", free=True), 0)


# ---------------------------------------------------------------------------
# Prosecute's chance (§ 10.5)
# ---------------------------------------------------------------------------


def judiciary_ceilings() -> dict:
    laws = parse("common/laws/te_judiciary_laws.txt")
    out = {}
    for name, (_op, body) in laws.items():
        for key, _o, v in items(body):
            if key == "modifier":
                for k, _oo, x in items(v):
                    if k == "country_judicial_independence_ceiling_add":
                        out[name] = float(x)
    return out


def case_model(ji, conn, support, armed=False, exposed=False, deed=False, tribunals=False, anger=False) -> float:
    sway = min(1, max(0, (100 - ji) / 100))
    out = 50 + 15 * armed + 10 * exposed + 20 * deed - (conn * 0.3 + support * 40) * sway + 15 * tribunals \
        + 20 * anger  # slice B1 (§ 10.10): a case opened in the year of public anger
    return paradox_round(min(95, max(5, out)))


def case_env(ji, conn, support, armed=False, exposed=False, deed=False, anger=None, case_end=None) -> dict:
    env = {"te_history_month_index": 1000, "var:te_judicial_independence": ji, "te_pa_v_conn": conn,
           "te_pa_ma_support_value": support, "te_pa_v_stage": 4 if armed else 3}
    if anger is not None:
        env["var:te_pa_org_anger_until"] = anger
    if case_end is not None:
        env["var:te_pa_org_case_end"] = case_end
    if exposed:
        env["var:te_pa_org_cell_known"] = 995
    if deed:
        env["var:te_pa_org_deed_month"] = 980
    return env


class CaseTest(unittest.TestCase):
    def test_the_judiciary_laws_are_read(self):
        ceilings = judiciary_ceilings()
        self.assertIn("law_executive_tribunals", ceilings)
        self.assertGreaterEqual(len(ceilings), 5)

    def test_the_chance_under_each_judiciary(self):
        for law, ji in judiciary_ceilings().items():
            tribunals = law == "law_executive_tribunals"
            for conn, support, armed, exposed, deed in itertools.product(
                    (0, 50, 100), (0.0, 0.25, 1.0), (False, True), (False, True), (False, True)):
                ev = OsaEval(case_env(ji, conn, support, armed, exposed, deed), {law})
                got = ev.value("te_pa_osa_case_chance")
                want = case_model(ji, conn, support, armed, exposed, deed, tribunals)
                self.assertEqual(got, want, (law, conn, support, armed, exposed, deed))
                self.assertTrue(5 <= got <= 95)

    def test_the_extremes(self):
        # A captive court, no evidence, Connections and support at their most: the floor.
        self.assertEqual(OsaEval(case_env(0, 100, 1.0), set()).value("te_pa_osa_case_chance"), 5)
        # An independent court is not swayed: sympathy counts for nothing; all the evidence and the tribunals: the cap.
        self.assertEqual(OsaEval(case_env(100, 100, 1.0), set()).value("te_pa_osa_case_chance"), 50)
        top = OsaEval(case_env(100, 0, 0.0, True, True, True), {"law_executive_tribunals"})
        self.assertEqual(top.value("te_pa_osa_case_chance"), 95)

    def test_the_year_of_public_anger(self):
        # Slice B1 (§ 10.10): +20 to a case opened while the anger runs (its end past the case's first month, the
        # case's end less its twelve months; before a case, this month), whenever its verdict falls
        for anger, case_end, angry in ((1006, None, True), (1000, None, False), (995, None, False),
                                       (1006, 1012, True), (1006, 1018, False), (1001, 1012, True),
                                       (1000, 1012, False), (None, 1012, False)):
            with self.subTest(anger=anger, case_end=case_end):
                ev = OsaEval(case_env(50, 20, 0.25, anger=anger, case_end=case_end), set())
                self.assertEqual(ev.value("te_pa_osa_case_chance"), case_model(50, 20, 0.25, anger=angry))


# ---------------------------------------------------------------------------
# A Sweep's cuts, and the wing after a conviction (§ 10.5)
# ---------------------------------------------------------------------------


def cut_model(held, cut, floored) -> float:
    out = max(0, held - cut)
    return max(out, 5) if floored else out


def cut_script(h, held, cut, floored) -> float:
    env = {"te_history_month_index": 1000, f"te_pa_v_{h}": held, "var:te_pa_org_cut": cut,
           f"te_pa_org_h_floored:H={h}": floored}
    return OsaEval(env).value(f"te_pa_osa_{h}_after_cut")


class SweepTest(unittest.TestCase):
    def cuts(self, em: bool) -> tuple:
        ev = OsaEval({"te_pa_osa_em_in_force": em})
        return ev.value("te_pa_osa_sweep_cut_start_value"), ev.value("te_pa_osa_sweep_cut_end_value")

    def test_the_cuts(self):
        self.assertEqual(self.cuts(False), (30, 10))
        self.assertEqual(self.cuts(True), (45, 15))
        self.assertEqual(OsaEval({}).value("te_pa_org_h_floor"), 5)

    def test_a_sweep_against_the_floor(self):
        for em, floored, cell, arm in itertools.product((False, True), (False, True), (0, 4, 20, 35, 60),
                                                        (0, 10, 25, 50)):
            start, end = self.cuts(em)
            c, a = cell, arm
            for cut in (start, end):
                c2, a2 = cut_script("cell", c, cut, floored), cut_script("arm", a, cut, False)
                self.assertEqual((c2, a2), (cut_model(c, cut, floored), cut_model(a, cut, False)),
                                 (em, floored, cell, arm, cut))
                c, a = c2, a2

    def test_the_wing_is_never_floored(self):
        self.assertEqual(block(ORG_TRIGGERS, "te_pa_org_floored_arm").split(), ["always", "=", "no"])


def reseed_limit() -> dict:
    body = effects()["te_pa_osa_quarter"][1]
    for key, _o, v in items(body):
        if key == "if":
            limit = next(x for k, _oo, x in items(v) if k == "limit")
            if any(k == "te_pa_org_open_arm" for k, _oo, _x in items(limit)):
                return v
    raise AssertionError("te_pa_osa_quarter has no wing reseed")


def reseed_script(month, arm, convict_month, stage=4, frozen=False, pledge_until=None, arm_from=4) -> float:
    """The arm after te_pa_osa_quarter's reseed at month `month` (arm_from 2: the Paramilitary flavor's militia)."""
    env = {"te_history_month_index": month, "te_pa_v_arm": arm, "te_pa_v_stage": stage,
           "te_pa_gen_org_arm_from": arm_from, "te_pa_org_frozen": frozen}
    if convict_month is not None:
        env["var:te_pa_org_convict_month"] = convict_month
    if pledge_until is not None:
        env["var:te_pa_org_deal_until"] = pledge_until
    ev = OsaEval(env)
    branch = reseed_limit()
    if not ev.holds(next(x for k, _o, x in items(branch) if k == "limit")):
        return arm
    for key, _o, v in items(branch):
        if key == "if" and ev.holds(next(x for k, _oo, x in items(v) if k == "limit")):
            return ev.value(next(x for k, _oo, x in items(v) if k == "set_variable")["value"][1])
        if key == "else":
            return ev.value(next(x for k, _oo, x in items(v) if k == "set_variable")["value"][1])
    raise AssertionError("no seed set")


class ReseedTest(unittest.TestCase):
    def test_disbanded_by_a_verdict_then_back_after_five_years(self):
        verdict = 1001  # a month that is not a quarter's
        quarters = range(1002, 1100, 3)
        arm = 0.0
        seen = []
        for q in quarters:
            arm = reseed_script(q, arm, verdict)
            seen.append((q, arm))
        first = min(q for q in quarters if q >= verdict + 60)
        self.assertEqual([q for q, a in seen if a > 0][0], first)
        self.assertTrue(all(a == 0 for q, a in seen if q < verdict + 60))
        self.assertEqual(dict(seen)[first], 10)

    def test_the_militia_reseeds_at_its_own_seed(self):
        self.assertEqual(reseed_script(2000, 0, None, stage=2, arm_from=2), 5)
        self.assertEqual(reseed_script(2000, 0, None, stage=4, arm_from=2), 10)
        self.assertEqual(reseed_script(2000, 0, None, stage=2), 0, "a wing closed at Militant does not reseed")
        self.assertEqual(reseed_script(2000, 0, None, stage=1, arm_from=2), 0, "nor a militia at Moderate")

    def test_never_while_frozen_or_under_a_pledge(self):
        self.assertEqual(reseed_script(2000, 0, None, frozen=True), 0)
        self.assertEqual(reseed_script(2000, 0, None, pledge_until=2010), 0)
        self.assertEqual(reseed_script(2000, 0, None, pledge_until=1990), 10)

    def test_a_held_wing_is_left_as_it_is(self):
        self.assertEqual(reseed_script(2000, 7, None), 7)


# ---------------------------------------------------------------------------
# The clocks frozen in an uprising (te_pa_osa_month)
# ---------------------------------------------------------------------------

FROZEN_CLOCKS = ("te_pa_org_case_end", "te_pa_org_sweep_until", "te_pa_org_inquiry_until", "te_pa_org_deal_until",
                 # A2b: a pledge on its Demand's law (§ 10.4): its five years wait out the freeze too
                 "te_pa_org_pl_until")


def frozen_shifts() -> list:
    """The variables te_pa_osa_month's frozen branch moves on, with the step, as (name, add)."""
    body = effects()["te_pa_osa_month"][1]
    first = next(v for k, _o, v in items(body) if k == "if")
    limit = next(v for k, _o, v in items(first) if k == "limit")
    assert dict((k, x) for k, _o, x in items(limit)) == {"te_pa_org_frozen": "yes"}, "the month's first test"
    out = []
    for key, _o, v in items(first):
        if key != "if":
            continue
        lim = dict((k, (o, x)) for k, o, x in items(next(x for k, _oo, x in items(v) if k == "limit")))
        change = next(x for k, _oo, x in items(v) if k == "change_variable")
        name, add = change["name"][1], float(change["add"][1])
        assert lim.get("has_variable", ("", ""))[1] == name, name
        assert lim.get(f"var:{name}") == (">=", "te_history_month_index"), name
        out.append((name, add))
    return out


class FrozenClockTest(unittest.TestCase):
    def test_the_clocks_wait(self):
        self.assertEqual(sorted(n for n, _a in frozen_shifts()), sorted(FROZEN_CLOCKS))
        self.assertTrue(all(a == 1 for _n, a in frozen_shifts()))

    def test_a_case_runs_on_by_the_months_it_had_left(self):
        # A case opened at 100 ends at 112; its movement rises at 105 and is defeated at 130.
        shifts = dict(frozen_shifts())
        clocks = {name: 112 for name in shifts}
        verdict = None
        for month in range(100, 200):
            frozen = 105 <= month < 130
            if frozen:
                for name in clocks:
                    if clocks[name] >= month:
                        clocks[name] += shifts[name]
            elif verdict is None and clocks["te_pa_org_case_end"] <= month:
                verdict = month
        self.assertEqual(verdict, 112 + (130 - 105))

    def test_a_waiting_sweep_holds_no_authority(self):
        self.assertIn("te_pa_org_frozen = no", block(OSA_VALUES, "te_pa_osa_sweeps_running"))

    def test_the_verdict_waits(self):
        body = block(OSA_EFFECTS, "te_pa_osa_month")
        self.assertLess(body.index("te_pa_org_frozen = yes"), body.index("te_pa_osa_case_verdict"))
        self.assertIn("else", body[body.index("te_pa_org_frozen = yes"):body.index("te_pa_osa_case_verdict")])


# ---------------------------------------------------------------------------
# Offer Terms (§ 15)
# ---------------------------------------------------------------------------


def terms_model(fv, mil, line_3, recognized=False, offer_recognizes=False, vanguard=False, broke=False) -> float:
    out = 30 + fv * 0.5 + 0 + 10 * (recognized or offer_recognizes) - (mil - line_3) - 10 * vanguard - 20 * broke
    return paradox_round(out)


def terms_script(fv, mil, line_3, recognized=False, offer_recognizes=False, vanguard=False, broke=False) -> float:
    env = {"te_history_month_index": 1000, "te_pa_v_fv": fv, "te_pa_v_mil": mil, "te_pa_gen_org_line_3": line_3,
           "te_pa_osa_terms_recognizes": offer_recognizes, "te_pa_gen_org_flavor": 1 if vanguard else 0,
           # A2b: an offer before the talks, with no Demand it would take up (the Demand's term, TermsTest below)
           "te_pa_org_talks_running": False, "te_pa_org_talks_ask_demand": 0}
    if recognized:
        env["var:te_pa_org_recog"] = 1
    if broke:
        env["var:te_pa_org_broke_month"] = 950
    return OsaEval(env).value("te_pa_org_terms_value")


# Readings covering each term (the design gives the formula, § 15, and no worked case for it): (inputs, the answer).
TERMS = [
    (dict(fv=40, mil=60, line_3=55, recognized=True), 55),
    (dict(fv=40, mil=60, line_3=55), 45),
    (dict(fv=40, mil=60, line_3=55, offer_recognizes=True), 55),
    (dict(fv=0, mil=70, line_3=45, vanguard=True), -5),
    (dict(fv=100, mil=80, line_3=55, broke=True), 35),
    (dict(fv=100, mil=40, line_3=55), 95),
    (dict(fv=0, mil=35, line_3=55), 50),
]


class TermsTest(unittest.TestCase):
    def test_the_formula_at_each_term(self):
        for kw, answer in TERMS:
            self.assertEqual(terms_model(**kw), answer, kw)
            self.assertEqual(terms_script(**kw), answer, kw)

    def test_accepted_at_fifty(self):
        self.assertEqual(OsaEval({}).value("te_pa_org_terms_line"), 50)

    def test_the_demand_and_recognition_terms(self):
        # A2b (§ 10.8): 15 where the offer takes up the Demand, 10 where it recognizes: while talks run, where the ask
        # is among those the government kept; before them, where an offer would take it up.
        def term(name, running=False, keeps=(), ask_demand=0, recognizes=False, recognized=False):
            env = {"te_pa_org_talks_running": running, "te_pa_org_talks_ask_demand": ask_demand,
                   "te_pa_osa_terms_recognizes": recognizes, "te_pa_org_terms_demand": 15}
            for a in (1, 2):
                env[f"te_pa_org_talks_keeps:A={a}"] = a in keeps
            if recognized:
                env["var:te_pa_org_recog"] = 1
            return OsaEval(env).value(name)
        self.assertEqual(term("te_pa_org_terms_demand_term"), 0)
        self.assertEqual(term("te_pa_org_terms_demand_term", ask_demand=15), 15)
        self.assertEqual(term("te_pa_org_terms_demand_term", running=True, keeps=(1,)), 15)
        self.assertEqual(term("te_pa_org_terms_demand_term", running=True, keeps=(2,), ask_demand=15), 0)
        self.assertEqual(term("te_pa_org_terms_recog_term", recognized=True, running=True), 10)
        self.assertEqual(term("te_pa_org_terms_recog_term", running=True, keeps=(2,)), 10)
        self.assertEqual(term("te_pa_org_terms_recog_term", running=True, keeps=(1,), recognizes=True), 0)
        self.assertEqual(term("te_pa_org_terms_recog_term", recognizes=True), 10)
        self.assertEqual(term("te_pa_org_terms_recog_term"), 0)


# ---------------------------------------------------------------------------
# The AI government (§ 15)
# ---------------------------------------------------------------------------


def ser(key, op, v) -> str:
    if isinstance(v, (dict, list)):
        return f"{key} {op} {{ " + " ".join(ser(*x) for x in items(v)) + " }"
    return f"{key} {op} {v}"


def chain(name: str) -> list:
    """An AI step's if / else_if chain as [(the action's effect, [its conditions])]."""
    out = []
    for key, _o, v in items(effects()[name][1]):
        assert key in ("if", "else_if"), (name, key)
        conds = [ser(*x) for x in items(next(x for k, _oo, x in items(v) if k == "limit"))]
        acts = []
        for k, _oo, x in items(v):
            if k in ("limit", "save_scope_as", "te_pa_org_ai_took"):
                continue
            acts += [kk for kk, _ooo, _xx in items(x)] if isinstance(x, (dict, list)) else [k]
        assert len(acts) == 1, (name, acts)
        out.append((acts[0], conds))
    return out


# Each condition the steps read, from a circumstance (one organization's, its country's).
CONDITIONS = {
    "te_pa_osa_can_terms = yes": lambda c: c["hidden"] and not c["pledge"] and c["terms_waited"],
    "te_pa_org_terms_value >= te_pa_org_terms_line": lambda c: c["terms_value"] >= 50,
    # P5 of the play-test notes of 2026-12-03: a Sweep needs Identification Documents (te_pa_osa_sweep_tech)
    "te_pa_osa_can_sweep = yes": lambda c: (c["hidden"] and (c["exposed"] or c["em"]) and not c["sweep_running"]
                                            and c["authority"] >= 100 and c["sweep_tech"]),
    "te_pa_osa_pledge_running = no": lambda c: not c["pledge"],
    "scope:te_pa_home = { te_pa_osa_police_can_sweep = yes }": lambda c: c["police"],
    "scope:te_pa_home = { te_pa_osa_can_em_set = yes te_pa_osa_armed_count >= 2 }":
        lambda c: not c["em_set"] and c["armed_n"] >= 2 and c["authority"] >= 150,
    # Auxiliary Deputization (2026-12-09): its leaders can't be prosecuted
    "te_pa_osa_can_prosecute = yes": lambda c: ((not c["hidden"] or c["exposed"]) and not c["case"] and not c["immune"]
                                                and not c["dep"]),
    "te_pa_osa_can_inquiry = yes": lambda c: not c["inquiry"],
    # Located: a holding exposed in the last three years, or a militia marching in the open (Actionable Secrecy)
    "te_pa_osa_located = no": lambda c: not c["exposed"],
    "te_pa_osa_ai_wrongs >= te_pa_osa_ai_half_mil": lambda c: c["wrongs_most"],
    "te_pa_osa_can_recognize = yes": lambda c: (not c["hidden"] and c["arch"] in (1, 3, 4) and not c["banned"]
                                                and not c["recog"]),
    "var:te_pa_ig_gov ?= 1": lambda c: c["ig_gov"],
    # an AI government grants a privilege only while the organization's privileges, with it, weigh 3 or less
    # (te_pa_pv_ai_room; the owner, 2026-12-08): recognition is weight 1
    "te_pa_pv_ai_room = { W = 1 }": lambda c: c["room"],
    "OR = { te_pa_v_stage = 1 te_pa_gen_org_arch = 1 te_pa_gen_org_arch = 3 }":
        lambda c: c["stage"] == 1 or c["arch"] in (1, 3),
    "te_pa_v_stage = 2": lambda c: c["stage"] == 2,
    "te_pa_osa_can_ban = yes": lambda c: not c["banned"],
    "var:te_pa_ig_marginal ?= 1": lambda c: c["marginal"],
    # foreign backing PR 4: a ban also while the organization is marked foreign-backed (te_pa_fb_marked_now)
    "OR = { scope:te_pa_home = { te_pa_osa_ban_free_now = yes } te_pa_fb_marked_now = yes }":
        lambda c: c["ban_free"] or c["marked"],
    # foreign backing PR 4: Bar Foreign Funding against a rival's or an enemy's open backing, from Militant up
    "te_pa_ob_ai_bars = yes": lambda c: c["ob_bars"],
    # A2b's Call Off the Strike (§ 10.2): the Union at Militant, its strike or the Strike entry running, not asked in
    # the last year, its Favor enough (test_pa_org_pt.py holds the trigger's lines); asked while the entry runs
    "te_pa_ofv_can_calloff = yes": lambda c: c["arch"] == 1 and c["stage"] == 2 and c["calloff_ok"],
    "scope:te_pa_home = { has_journal_entry = je_strike }": lambda c: c["strike_je"],
}

# The triggers behind those conditions, line by line, as the circumstances above read them (so a gate dropped from
# a trigger fails here, not only in the game).
TRIGGER_LINES = {
    "te_pa_osa_can_terms": {"te_pa_osa_live = yes", "te_pa_osa_hidden_stage = yes", "te_pa_osa_pledge_running = no",
                            "te_pa_osa_terms_waited = yes"},
    # P5: what the moment asks (te_pa_osa_sweep_ready), and the technology on the organization's country
    "te_pa_osa_can_sweep": {"te_pa_osa_sweep_ready = yes", "owner ?= { te_pa_osa_sweep_tech = yes }"},
    "te_pa_osa_sweep_ready": {"te_pa_osa_live = yes", "te_pa_osa_hidden_stage = yes",
                              "OR = { te_pa_osa_located = yes owner ?= { te_pa_osa_em_in_force = yes } }",
                              "te_pa_osa_sweep_running = no",
                              "owner ?= { te_pa_free_authority >= te_pa_osa_sweep_authority }"},
    "te_pa_osa_sweep_tech": {"has_technology_researched = identification_documents"},
    "te_pa_osa_can_em_set": {"te_pa_osa_em_set = no", "te_pa_osa_any_armed = yes",
                             "te_pa_free_authority >= te_pa_osa_em_authority"},
    "te_pa_osa_can_prosecute": {"te_pa_osa_live = yes", "te_pa_osa_leaders_known = yes",
                                "te_pa_osa_case_running = no", "te_pa_osa_immune = no",
                                "NOT = { has_variable = te_pa_pv_dep }"},
    "te_pa_osa_police_can_sweep": {"NOT = { has_law = law_type:law_no_police }"},
}


def model_action(c) -> str | None:
    """§ 15, steps 4 to 7, with A1b's gates: what an AI government does about one organization this quarter."""
    can_prosecute = ((not c["hidden"] or c["exposed"]) and not c["case"] and not c["immune"] and not c["pledge"]
                     and not c["dep"])
    can_terms = c["hidden"] and not c["pledge"] and c["terms_waited"]
    if c["stage"] == 4:
        if can_terms and c["terms_value"] >= 50:
            return "te_pa_osa_terms"
        if ((c["exposed"] or c["em"]) and not c["sweep_running"] and c["authority"] >= 100 and c["police"]
                and not c["pledge"] and c["sweep_tech"]):
            return "te_pa_osa_sweep"
        if not c["em_set"] and c["armed_n"] >= 2 and c["authority"] >= 150:
            return "te_pa_osa_em_on"
        if can_prosecute:
            return "te_pa_osa_prosecute"
        return None
    if c["stage"] == 3:
        if not c["inquiry"] and not c["exposed"]:
            return "te_pa_osa_inquiry"
        if can_prosecute:
            return "te_pa_osa_prosecute"
        if can_terms and c["wrongs_most"]:
            return "te_pa_osa_terms"
        return None
    recognizable = c["arch"] in (1, 3, 4) and not c["banned"] and not c["recog"]
    if recognizable and c["ig_gov"] and c["room"] and (c["stage"] == 1 or c["arch"] in (1, 3)):
        return "te_pa_osa_recognize"
    if (c["stage"] == 2 and not c["banned"] and not c["pledge"] and c["marginal"]
            and (c["ban_free"] or c["marked"])):
        return "te_pa_osa_ban"
    if c["ob_bars"] and not c["pledge"]:
        return "te_pa_ob_bar"
    if c["arch"] == 1 and c["stage"] == 2 and c["calloff_ok"] and c["strike_je"]:
        return "te_pa_ofv_calloff"
    return None


STEP_BY_STAGE = {4: "te_pa_org_ai_armed", 3: "te_pa_org_ai_underground", 2: "te_pa_org_ai_open",
                 1: "te_pa_org_ai_open"}

CIRCUMSTANCE = {"hidden": False, "pledge": False, "terms_waited": True, "terms_value": 0, "exposed": False,
                "em": False, "sweep_running": False, "authority": 200, "police": True, "em_set": False, "armed_n": 1,
                "case": False, "immune": False, "inquiry": False, "wrongs_most": False, "arch": 1, "banned": False,
                "recog": False, "ig_gov": False, "marginal": False, "ban_free": False, "stage": 1,
                "calloff_ok": False, "strike_je": False, "sweep_tech": True, "room": True, "dep": False,
                "marked": False, "ob_bars": False}

# Variations, each a key and the values it takes, over which the table is run for each stage.
VARIED = {
    4: {"terms_value": (40, 60), "exposed": (False, True), "em": (False, True), "pledge": (False, True),
        "authority": (50, 120, 200), "police": (False, True), "armed_n": (1, 2), "em_set": (False, True),
        "case": (False, True), "sweep_tech": (False, True)},
    3: {"inquiry": (False, True), "exposed": (False, True), "pledge": (False, True), "case": (False, True),
        "wrongs_most": (False, True), "terms_waited": (False, True), "dep": (False, True)},
    2: {"arch": (1, 2, 3, 4), "ig_gov": (False, True), "marginal": (False, True), "ban_free": (False, True),
        "marked": (False, True), "ob_bars": (False, True),
        "pledge": (False, True), "banned": (False, True), "recog": (False, True), "calloff_ok": (False, True),
        "strike_je": (False, True), "room": (False, True)},
    1: {"arch": (1, 2, 4), "ig_gov": (False, True), "recog": (False, True), "banned": (False, True),
        "calloff_ok": (False, True), "strike_je": (False, True), "room": (False, True)},
}


def script_action(c) -> str | None:
    for action, conds in chain(STEP_BY_STAGE[c["stage"]]):
        missing = [x for x in conds if x not in CONDITIONS]
        assert not missing, f"an AI condition the table does not model: {missing}"
        if all(CONDITIONS[x](c) for x in conds):
            return action
    return None


class AiTableTest(unittest.TestCase):
    def test_the_triggers_hold_the_gates_the_table_reads(self):
        trig = triggers()
        for name, lines in TRIGGER_LINES.items():
            got = {ser(*x) for x in items(trig[name][1])}
            self.assertEqual(got, lines, name)
        ev = OsaEval({})
        self.assertEqual((ev.value("te_pa_osa_sweep_authority"), ev.value("te_pa_osa_em_authority")), (100, 150))

    def test_the_order_by_stage_and_circumstance(self):
        for stage, varied in VARIED.items():
            keys = list(varied)
            for combo in itertools.product(*(varied[k] for k in keys)):
                c = dict(CIRCUMSTANCE, stage=stage, hidden=stage >= 3, **dict(zip(keys, combo)))
                self.assertEqual(script_action(c), model_action(c), c)

    def test_the_pledge_is_kept(self):
        # Under an amnesty's pledge no step Prosecutes, Sweeps or Bans.
        for stage, varied in VARIED.items():
            keys = list(varied)
            for combo in itertools.product(*(varied[k] for k in keys)):
                c = dict(CIRCUMSTANCE, stage=stage, hidden=stage >= 3, **dict(zip(keys, combo)))
                if c["pledge"]:
                    self.assertNotIn(script_action(c), ("te_pa_osa_prosecute", "te_pa_osa_sweep", "te_pa_osa_ban"),
                                     c)

    def test_the_steps_run_most_militant_first_and_once_a_quarter(self):
        body = block(OSA_EFFECTS, "te_pa_org_ai_quarter")
        steps = [body.index(f"{s} = yes") for s in ("te_pa_org_ai_pair", "te_pa_org_ai_armed",
                                                    "te_pa_org_ai_underground", "te_pa_org_ai_open")]
        self.assertEqual(steps, sorted(steps))
        self.assertEqual(body.count("order_by = te_pa_osa_ai_order"), 3)
        self.assertEqual(body.count("has_variable = te_pa_osa_ai_done"), 3)
        self.assertEqual(body.count("te_pa_osa_live = yes"), 4, "the pairing and each step walk live organizations")

    def test_the_pairing(self):
        # Step 2: suppressed where Restrained, the speech law allows it and 100 authority is free; let go of its own
        # suppression when the posture moves, the law forbids it or free authority falls below 0.
        branches = [(k, v) for k, _o, v in items(effects()["te_pa_org_ai_pair"][1])]
        self.assertEqual([k for k, _v in branches], ["if", "else_if"])
        place = ser("limit", "=", next(x for k, _o, x in items(branches[0][1]) if k == "limit"))
        self.assertIn("te_pa_free_authority >= te_pa_osa_ai_supp_authority", place)
        self.assertIn("NOT = { has_law = law_type:law_protected_speech }", place)
        self.assertIn("var:te_pa_posture ?= -1", place)
        let_go = ser("limit", "=", next(x for k, _o, x in items(branches[1][1]) if k == "limit"))
        self.assertIn("has_variable = te_pa_org_ai_supp", let_go)
        self.assertIn("te_pa_free_authority < 0", let_go)
        self.assertEqual(OsaEval({}).value("te_pa_osa_ai_supp_authority"), 100)


def flat(rel: str, name: str) -> str:
    return re.sub(r"\s+", " ", block(rel, name))


class SuppressSelfCheckTest(unittest.TestCase):
    """org_ai_suppress (#2302): read OK in Greece (1900) and BROKEN in Sokoto (2003) on 2026-12-02. The first version
    read any movement of the reading country holding the pairing's mark; the check now reads the movement it armed on,
    at that country's next quarter, and gives no verdict where the pairing would no longer hold the suppression."""

    def test_the_arm_holds_the_movement_itself(self):
        arm = flat(OSA_EFFECTS, "te_pa_org_ai_pair")
        self.assertIn("limit = { NOT = { has_global_variable = te_pa_sc_org_supp2_month } "
                      "NOT = { has_global_variable = te_pa_sc_org_supp2_read } }", arm)
        for name, value in (("month", "te_history_month_index"), ("mv", "this"), ("mvn", "te_pa_gen_mv_n"),
                            ("home", "scope:te_pa_home"), ("took", "te_pa_osa_row_suppr")):
            with self.subTest(name=name):
                self.assertIn(f"set_global_variable = {{ name = te_pa_sc_org_supp2_{name} value = {value} }}", arm)
        # armed by the pairing's suppression, after its mark
        pair = flat(OSA_EFFECTS, "te_pa_org_ai_pair")
        self.assertLess(pair.index("set_suppression = yes"), pair.index("NOT = { has_global_variable = te_pa_sc_org_supp2_month }"))
        self.assertLess(pair.index("name = te_pa_org_ai_supp value = 1"), pair.index("NOT = { has_global_variable = te_pa_sc_org_supp2_month }"))
        # every global the arm sets, the drop removes
        armed = set(re.findall(r"set_global_variable = \{ name = (te_pa_sc_org_supp2_\w+)", arm))
        dropped = set(re.findall(r"remove_global_variable = (\w+)", flat(OSA_EFFECTS, "te_pa_osa_selfcheck_suppress_drop")))
        self.assertEqual(armed, dropped)

    def test_the_read_reads_the_armed_movement_only(self):
        read = flat(OSA_EFFECTS, "te_pa_osa_selfcheck_suppress_read")
        self.assertNotIn("random_political_movement", read, "the first version's read: any marked movement")
        self.assertIn("global_var:te_pa_sc_org_supp2_home ?= this", read)
        self.assertIn("global_var:te_pa_sc_org_supp2_mv ?= { if = { limit = { global_var:te_pa_sc_org_supp2_mvn = "
                      "te_pa_gen_mv_n } save_scope_as = te_pa_sc_supp_mv } }", read)
        self.assertIn("limit = { NOT = { exists = scope:te_pa_sc_supp_mv } }", read)
        # a verdict, or none; the arm let go either way, and a lapsed arm too
        for line in ("TE_SELF_CHECK OK org_ai_suppress", "TE_SELF_CHECK BROKEN org_ai_suppress",
                     "TE_SELF_CHECK NO_VERDICT org_ai_suppress why=[", "TE_SELF_CHECK NO_VERDICT org_ai_suppress why=8"):
            with self.subTest(line=line):
                self.assertIn(line, read)
        self.assertEqual(read.count("te_pa_osa_selfcheck_suppress_drop = yes"), 2)
        self.assertIn("global_var:te_pa_sc_org_supp2_month < te_pa_osa_sc_supp_lapse", read)
        self.assertEqual(OsaEval({"te_history_month_index": 24040}).value("te_pa_osa_sc_supp_lapse"), 24034)
        # the verdict only where none of the exclusions held
        verdict = read[read.index("limit = { global_var:te_pa_sc_supp_why ?= 0 }"):]
        self.assertLess(verdict.index("set_global_variable = { name = te_pa_sc_org_supp2_read value = 1 }"),
                        verdict.index("TE_SELF_CHECK OK"))

    def test_the_read_excludes_what_the_pairing_would_let_go(self):
        # Each condition on which the pairing lets go of its suppression, and the mark it lets go by, is an exclusion
        # of the read: no verdict where the pairing would no longer hold it.
        read = flat(OSA_EFFECTS, "te_pa_osa_selfcheck_suppress_read")
        exclusions = re.findall(r"else_if = \{ limit = \{ (.*?) \} set_global_variable = \{ name = te_pa_sc_supp_why "
                                r"value = (\d) \}", read)
        whys = {int(w): cond for cond, w in exclusions}
        self.assertEqual(sorted(whys), [2, 3, 4, 5, 6, 7])
        self.assertIn("NOT = { has_variable = te_pa_org_ai_supp }", whys[2])
        self.assertIn("te_pa_osa_live = no", whys[3])
        self.assertIn("NOT = { var:te_pa_posture ?= -1 }", whys[4])
        self.assertEqual("has_law = law_type:law_protected_speech", whys[5])
        self.assertEqual("is_ai = no", whys[6])
        self.assertEqual("te_pa_free_authority < 0", whys[7])
        let_go = flat(OSA_EFFECTS, "te_pa_org_ai_pair").split("else_if", 1)[1]
        for cond in ("var:te_pa_posture ?= -1", "has_law = law_type:law_protected_speech", "te_pa_free_authority < 0",
                     "has_variable = te_pa_org_ai_supp"):
            with self.subTest(cond=cond):
                self.assertIn(cond, let_go)
                self.assertIn(cond, " ".join(whys.values()))

    def test_every_country_reads_before_its_pairing(self):
        # Called from te_pa_quarter, not inside te_pa_org_ai_quarter's AI gate: a country no longer governed by the AI
        # reads its arm (why=6) rather than never reading it.
        quarter = flat("common/scripted_effects/te_pa_core_effects.txt", "te_pa_quarter")
        self.assertLess(quarter.index("te_pa_osa_selfcheck_suppress_read = yes"), quarter.index("te_pa_org_ai_quarter = yes"))
        self.assertNotIn("te_pa_osa_selfcheck_suppress_read", flat(OSA_EFFECTS, "te_pa_org_ai_quarter"))

    def test_the_first_versions_markers_are_retired(self):
        # Renamed so a game that read the first version arms again (a comment may name them).
        for path in ROOT.glob("common/**/*.txt"):
            source = "\n".join(line.split("#", 1)[0]
                               for line in path.read_text(encoding="utf-8-sig", errors="replace").splitlines())
            for old in ("te_pa_sc_org_supp_month", "te_pa_sc_org_supp_read", "te_pa_sc_supp_mvn"):
                with self.subTest(path=path.name, old=old):
                    self.assertNotRegex(source, rf"\b{old}\b")

    def test_each_figure_a_line_prints_is_set_and_the_staged_ones_removed(self):
        read = flat(OSA_EFFECTS, "te_pa_osa_selfcheck_suppress_read")
        arm = flat(OSA_EFFECTS, "te_pa_org_ai_pair")
        printed = set(re.findall(r"GetGlobalVariable\('(\w+)'\)", read))
        set_here = set(re.findall(r"set_global_variable = \{ name = (\w+)", read + arm))
        self.assertTrue(printed)
        self.assertLessEqual(printed, set_here)
        staged = set(re.findall(r"set_global_variable = \{ name = (te_pa_sc_supp_\w+)", read))
        removed = set(re.findall(r"remove_global_variable = (te_pa_sc_supp_\w+)", read))
        self.assertEqual(staged, removed)


# The AI posture's leaf conditions (te_pa_org_ai_posture), from a circumstance: the stage, whether the movement has a
# group it influences (te_pa_ma_ig set), whether that group is in government (te_pa_ig_gov is set from the same live
# read each turn) and whether it is the strongest there.
POSTURE_LEAVES = {
    "var:te_pa_ig_gov ?= 1": lambda c: c["has_ig"] and c["in_gov"],
    "te_pa_osa_open_stage = yes": lambda c: c["stage"] <= 2,
    "te_pa_osa_hidden_stage = yes": lambda c: c["stage"] >= 3,
}


def posture_holds(key, op, v, c, log) -> bool:
    """One line of the posture's limits, as the engine evaluates it: a limit stops at its first false line, and
    is_strongest_ig_in_government on a group outside government logs a script error (read in game, 2026-12-02)."""
    if key in ("OR", "AND"):
        lines = list(items(v))
        test = any if key == "OR" else all
        return test(posture_holds(*x, c, log) for x in lines)
    if key == "NOT":
        lines = list(items(v))
        assert len(lines) == 1, lines
        return not posture_holds(*lines[0], c, log)
    if key == "var:te_pa_ma_ig" and op == "?=":
        if not c["has_ig"]:
            return False
        for k, _o, x in items(v):
            if k == "is_in_government":
                ok = c["in_gov"] == (x == "yes")
            elif k == "is_strongest_ig_in_government":
                if not c["in_gov"]:
                    log.append(c)
                    ok = False
                else:
                    ok = c["strongest"] == (x == "yes")
            else:
                raise AssertionError(f"a line the posture model does not read: {k}")
            if not ok:
                return False
        return True
    line = ser(key, op, v)
    assert line in POSTURE_LEAVES, f"a posture condition the model does not read: {line}"
    return POSTURE_LEAVES[line](c)


def model_posture(c) -> int:
    """§ 15: Favored where its group is in government and it is Moderate or Militant, or where its group is the
    strongest in government; Restrained at Underground and Armed unless its group is in government; else Tolerated."""
    governs = c["has_ig"] and c["in_gov"]
    if (governs and c["stage"] <= 2) or (governs and c["strongest"]):
        return 1
    if c["stage"] >= 3 and not governs:
        return -1
    return 0


def script_posture(c, log) -> int:
    outer = effects()["te_pa_org_ai_posture"][1]
    (_k, _o, ai), = [x for x in items(outer) if x[0] == "if"]
    assert ser("limit", "=", next(x for k, _oo, x in items(ai) if k == "limit")) == \
        "limit = { scope:te_pa_home = { is_ai = yes } }"
    for key, _op, v in items(ai):
        if key == "limit":
            continue
        limit = next((x for k, _oo, x in items(v) if k == "limit"), None)
        if key == "else" or all(posture_holds(*x, c, log) for x in items(limit)):
            (posture,) = [x["POSTURE"][1] for k, _oo, x in items(v) if k == "te_pa_set_posture"]
            return int(posture)
    raise AssertionError("no posture set")


def strongest_unguarded(source: str) -> list:
    """The lines of a file where is_strongest_ig_in_government is asked of a group not first tested with
    is_in_government = yes: neither an earlier line of the same block nor the limit of the if / trigger_if around it."""
    code = "\n".join(line.split("#", 1)[0] for line in source.splitlines())
    guard = re.compile(r"\bis_in_government\s*=\s*yes\b")
    out = []
    for m in re.finditer(r"\bis_strongest_ig_in_government\b", code):
        depth, i = 0, m.start()
        while i > 0:
            i -= 1
            depth += {"}": 1, "{": -1}.get(code[i], 0)
            if depth < 0:
                break
        segment = code[i + 1:m.start()]
        flat, nested, d = [], [], 0
        for ch in segment:
            if ch == "{":
                d += 1
            (flat if d == 0 else nested).append(ch)
            if ch == "}":
                d -= 1
        opener = code[:i].rstrip()
        guarded = bool(guard.search("".join(flat))) or (
            re.search(r"\b(trigger_if|if|else_if)\s*=$", opener) is not None
            and re.search(r"\blimit\s*=\s*\{[^{}]*\bis_in_government\s*=\s*yes\b", segment) is not None)
        if not guarded:
            out.append(code.count("\n", 0, m.start()) + 1)
    return out


class AiPostureTest(unittest.TestCase):
    def test_the_posture_by_stage_and_group(self):
        for stage, has_ig, in_gov, strongest in itertools.product((1, 2, 3, 4), (False, True), (False, True),
                                                                  (False, True)):
            if strongest and not in_gov:
                continue  # the strongest in government is in it
            c = {"stage": stage, "has_ig": has_ig, "in_gov": in_gov, "strongest": strongest}
            self.assertEqual(script_posture(c, []), model_posture(c), c)

    def test_the_strongest_is_asked_only_of_a_group_in_government(self):
        # The engine logs "Scoped IG cannot be the strongest IG in government, because it is not in the government!"
        # at each is_strongest_ig_in_government on a group outside it (2026-12-02: nine lines in two game months, one
        # an organization's turn): the posture tests is_in_government first, in the same scope.
        for stage, has_ig, in_gov in itertools.product((1, 2, 3, 4), (False, True), (False, True)):
            log = []
            script_posture({"stage": stage, "has_ig": has_ig, "in_gov": in_gov, "strongest": False}, log)
            self.assertEqual(log, [], "is_strongest_ig_in_government asked of a group outside government")
        found = {}
        for path in sorted((*ROOT.glob("common/**/*.txt"), *ROOT.glob("events/**/*.txt"))):
            source = path.read_text(encoding="utf-8-sig", errors="replace")
            if "is_strongest_ig_in_government" in source:
                found[path.relative_to(ROOT).as_posix()] = strongest_unguarded(source)
        self.assertIn(OSA_EFFECTS, found)
        self.assertEqual({k: v for k, v in found.items() if v}, {},
                         "test is_in_government = yes before is_strongest_ig_in_government, in the same scope")

    def test_the_guard_finder(self):
        self.assertEqual(strongest_unguarded("a = {\n\tig:x ?= { is_strongest_ig_in_government = yes }\n}"), [2])
        self.assertEqual(strongest_unguarded("a = { is_in_government = yes is_strongest_ig_in_government = yes }"), [])
        self.assertEqual(strongest_unguarded(
            "a = { b = { is_in_government = yes } is_strongest_ig_in_government = yes }"), [1])
        self.assertEqual(strongest_unguarded(
            "trigger_if = { limit = { is_in_government = yes } is_strongest_ig_in_government = yes }"), [])
        self.assertEqual(strongest_unguarded(
            "a = { # is_in_government = yes\n is_strongest_ig_in_government = yes }"), [2])


if __name__ == "__main__":
    unittest.main()
