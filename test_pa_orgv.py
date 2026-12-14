"""Private Actors organizations, slice A2a: the Union's turn, its verbs' sizes and the firms' hooks
(docs/superpowers/specs/2026-12-01-pa-organizations-design.md § 10.3, § 10.6, § 10.7, § 11.1, § 21.1, § 21.4, § 21.8,
§ 21.15, § 21.18).

Each value is evaluated from the script (te_pa_orgv_values.txt and the values it reads, by test_pa_org's evaluator)
and held to a Python model written from the design's figures, so a play-test that moves a figure, or a later slice that
moves a term, hears of it here. Pinned:

- each verb's size and price (§ 10.3, § 21.1): Drive's step 10 x reach on the town (capped at the rivals' 30), a
  Strike's 20 x reach on its firm's Labor Peace for six months, a Boycott's 5 x the open body's reach off Standing and
  Connections (never below 0), each for a quarter's dues; the reach of the network (strength / 50, 0.2 to 1.5) for a
  secret verb, of the open body otherwise;
- the seven goals' pressures and weights (§ 10.6, § 21.4, § 15) across readings, by archetype (slice B1 adds Power,
  the Vanguard or paramilitary's);
- the firms' hooks (§ 11.1, § 21.15): strikebreaking's pressure 5, outrage +5 and +10 held to 30, Send Troops' repress
  +5 and Favor -5, the others' Favor +5, welfare's year and Keep the Peace's term easing hardship 2;
- the rivals' keys org and cell (§ 21.8): the cut held to the ceiling before pressure less the floor, 0 to 30, and each
  ceiling less its own cut;
- a firm with no Union in its country reads what it read before (the brief's requirement): its Labor Peace pressure
  (te_pa_p_labor_value) with no strike mark at its seat is the old formula exactly, and its rivals' cuts are the old
  four's; the hooks write nothing on the firm, each hook site is one call, and the turn's verb lists are § 21.4's.

Run: .venv/bin/python -m pytest test_pa_orgv.py -q
"""

import itertools
import re
import unittest
from pathlib import Path

from test_pa_org import Eval, block, cfg, items, parse, text

ROOT = Path(__file__).resolve().parent

ORGV_VALUES = "common/script_values/te_pa_orgv_values.txt"
ORGV_EFFECTS = "common/scripted_effects/te_pa_orgv_effects.txt"
ORGV_TRIGGERS = "common/scripted_triggers/te_pa_orgv_triggers.txt"
GOALS_VALUES = "common/script_values/te_pa_goals_values.txt"
WF_EFFECTS = "common/scripted_effects/te_pa_workforce_effects.txt"
FV_EFFECTS = "common/scripted_effects/te_pa_favor_effects.txt"
VALUE_FILES = (ORGV_VALUES, "common/script_values/te_pa_org_values.txt", "common/script_values/te_pa_osa_values.txt",
               "common/script_values/te_pa_rivals_values.txt", GOALS_VALUES,
               "common/script_values/te_pa_core_values.txt")

_CACHE: dict = {}


def values() -> dict:
    if "values" not in _CACHE:
        merged = {}
        for rel in VALUE_FILES:
            merged.update(parse(rel))
        # the orgv file's own definitions win (none is defined twice: OwnTest)
        merged.update(parse(ORGV_VALUES))
        _CACHE["values"] = merged
    return _CACHE["values"]


def fig(name: str) -> float:
    return float(values()[name][1])


class OrgvEval(Eval):
    """test_pa_org's evaluator with a scope change in a value (`scope:x ?= { ... }`, `var:x ?= { ... }`) read in the
    readings env[f"in:{key}"] where env[f"exists:{key}"] holds, `round`, and a trigger in `X ?= { trigger }` read as
    env[f"{X}.{trigger}"]."""

    def __init__(self, env: dict):
        super().__init__(values(), env)

    def holds(self, limit) -> bool:
        for key, op, v in items(limit):
            if op == "?=" and isinstance(v, (dict, list)):
                inner = [k for k, _o, _x in items(v)]
                ok = bool(self.env.get(f"{key}." + ".".join(inner), False))
            elif key == "owner" and isinstance(v, (dict, list)):
                ok = all(bool(self.env[f"owner.{k}" if x == "yes" else f"owner.{k}:{x}"]) for k, _o, x in items(v))
            elif key.startswith("te_pa_gen_") and isinstance(v, (dict, list)):
                # a generated trigger called with its arguments (te_pa_gen_od_open = { VAR = te_pa_org_demand })
                ok = bool(self.env[key])
            else:
                ok = super().holds({key: (op, v)})
            if not ok:
                return False
        return True

    def block(self, body, out: float = 0.0) -> float:
        taken = False
        for key, op, v in items(body):
            if key == "limit":
                continue
            if isinstance(key, str) and key.startswith(("scope:", "var:")) and isinstance(v, (dict, list)):
                if self.env.get(f"exists:{key}"):
                    out = OrgvEval(self.env[f"in:{key}"]).block(v, out)
            elif key == "round":
                out = float(int(out + 0.5))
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
                out = super().block({key: (op, v)}, out)
        return out


def ev(name: str, env: dict) -> float:
    return OrgvEval(dict(env)).num(name)


def clamp(x, lo, hi):
    return max(lo, min(hi, x))


def reach(strength: float) -> float:
    """§ 21.1: strength / 50, held to 0.2 to 1.5."""
    return clamp(strength / 50, 0.2, 1.5)


# ---------------------------------------------------------------------------
# The verbs' sizes and prices (§ 10.3, § 21.1, § 21.8)
# ---------------------------------------------------------------------------

def org_env(org=0.0, cell=0.0, hidden=False, funds_year=400.0) -> dict:
    env = {"te_history_month_index": 1000, "te_pa_osa_hidden_stage": hidden, "te_pa_funds_year": funds_year}
    if org:
        env["var:te_pa_org"] = org
    if cell:
        env["var:te_pa_cell"] = cell
    return env


class VerbSizeTest(unittest.TestCase):
    def test_the_named_first_guesses(self):
        for name, want in (("te_pa_orgv_drive_step", 10), ("te_pa_orgv_strike_months", 6),
                           ("te_pa_orgv_strike_labor", 20), ("te_pa_orgv_boycott_cut", 5),
                           ("te_pa_orgv_price_share", 0.25), ("te_pa_orgv_sb_step", 5), ("te_pa_orgv_sb_outrage", 5),
                           ("te_pa_orgv_blood_griev", 2), ("te_pa_orgv_blood_outrage", 10),
                           ("te_pa_orgv_troops_griev", 1), ("te_pa_orgv_troops_repress", 5),
                           ("te_pa_orgv_troops_fv", 5), ("te_pa_orgv_hit_fv", 5), ("te_pa_orgv_mild_months", 12),
                           ("te_pa_ml_hardship_ease", 2), ("te_pa_orgv_vgr_cap", 3)):
            with self.subTest(figure=name):
                self.assertEqual(fig(name), want)
        # every figure sits under a comment naming the design's section (the brief: "the design's section beside it")
        src = text(ORGV_VALUES).splitlines()
        for i, line in enumerate(src):
            m = re.match(r"^(te_pa_\w+) = -?[\d.]+$", line)
            if not m:
                continue
            above = []
            j = i - 1
            while j >= 0 and not src[j].startswith("#"):
                j -= 1
            while j >= 0 and src[j].startswith("#"):
                above.append(src[j])
                j -= 1
            with self.subTest(figure=m.group(1)):
                self.assertTrue(any("§" in a or "first guess" in a.lower() for a in above), m.group(1))

    def test_the_reach_open_and_secret(self):
        for org, cell in itertools.product((0, 5, 10, 25, 50, 60, 75, 100), (0, 5, 30, 90)):
            with self.subTest(org=org, cell=cell):
                self.assertAlmostEqual(ev("te_pa_org_reach_org", org_env(org, cell)), reach(org))
                self.assertAlmostEqual(ev("te_pa_org_reach_cell", org_env(org, cell)), reach(cell))
                self.assertAlmostEqual(ev("te_pa_orgv_reach_now", org_env(org, cell)), reach(org))
                self.assertAlmostEqual(ev("te_pa_orgv_reach_now", org_env(org, cell, hidden=True)), reach(cell))

    def test_drive(self):
        for org, cell, hidden in itertools.product((0, 20, 50, 100), (0, 40), (False, True)):
            env = org_env(org, cell, hidden)
            r = reach(cell if hidden else org)
            with self.subTest(org=org, cell=cell, hidden=hidden):
                self.assertAlmostEqual(ev("te_pa_orgv_drive_step_value", env), 10 * r)
        # on the firm: its town's pressure before the press plus the staged step, held to 0 to the rivals' cap (30)
        for old, step in itertools.product((0, 10, 25, 30), (2, 10, 15)):
            firm = {"te_pa_rv_v_old": old, "scope:te_pa_orgv_mv.var:te_pa_orgv_step": step}
            with self.subTest(old=old, step=step):
                self.assertAlmostEqual(ev("te_pa_orgv_rv_after_step", firm), clamp(old + step, 0, 30))

    def test_strike(self):
        for org, cell, hidden in itertools.product((0, 20, 50, 100), (0, 40), (False, True)):
            env = org_env(org, cell, hidden)
            with self.subTest(org=org, cell=cell, hidden=hidden):
                self.assertAlmostEqual(ev("te_pa_orgv_strike_pts_value", env), 20 * reach(cell if hidden else org))
        self.assertEqual(ev("te_pa_orgv_strike_end", {"te_history_month_index": 1000}), 1006)
        # the seat's term: the points while the mark runs, 0 once it has ended or where none was set
        state = {"te_history_month_index": 1000, "var:te_pa_st_strike_until": 1003, "var:te_pa_st_strike_pts": 14}
        self.assertEqual(ev("te_pa_orgv_st_strike_term", state), 14)
        self.assertEqual(ev("te_pa_orgv_st_strike_term", {**state, "var:te_pa_st_strike_until": 1000}), 0)
        self.assertEqual(ev("te_pa_orgv_st_strike_term", {"te_history_month_index": 1000}), 0)
        # the modifier's own size: building_throughput_add -0.05 at the reach's multiplier
        mods = parse("common/static_modifiers/te_pa_modifiers.txt")
        self.assertEqual(float(mods["te_pa_org_strike"][1]["building_throughput_add"][1]), -0.05)
        # its secret copy (A2a's review: the description by what the government knows) has the same effect, only
        self.assertEqual(mods["te_pa_org_strike_secret"], mods["te_pa_org_strike"])

    def test_boycott(self):
        for org, cell in itertools.product((0, 20, 50, 100), (0, 40)):
            with self.subTest(org=org, cell=cell):
                self.assertAlmostEqual(ev("te_pa_orgv_boycott_step_value", org_env(org, cell)), 5 * reach(org))
        for stand, conn, step in itertools.product((0, 3, 50, 100), (0, 4, 60), (1, 5, 7.5)):
            firm = {"var:te_pa_stand": stand, "var:te_pa_conn": conn, "scope:te_pa_orgv_mv.var:te_pa_orgv_step": step}
            with self.subTest(stand=stand, conn=conn, step=step):
                self.assertAlmostEqual(ev("te_pa_orgv_stand_after_boycott", firm), clamp(stand - step, 0, 100))
                self.assertAlmostEqual(ev("te_pa_orgv_conn_after_boycott", firm), clamp(conn - step, 0, 100))

    def test_the_price_is_a_quarters_dues(self):
        for dues in (0, 120, 400, 2500):
            with self.subTest(dues=dues):
                self.assertAlmostEqual(ev("te_pa_orgv_price_value", {"te_pa_funds_year": dues}), dues / 4)


# ---------------------------------------------------------------------------
# The goals (§ 10.6, § 21.4, § 15)
# ---------------------------------------------------------------------------

def goal_env(**kw) -> dict:
    r = {"desired": True, "activism": 0.4, "recog": False, "banned": False, "gov": False, "floored": "org", "org": 20,
         "org_ceil": 50, "cell": 0, "cell_ceil": 0, "posture": 0, "case": False, "convict": None, "immune": None,
         "sweep": None, "towns": 0, "labor_law": False, "strike_je": False, "foe": None, "bold": 0.0, "force": 0.0,
         "listed": True, "open": True, "arch": 1, "hidden": False, "mil": 0.0}
    r.update(kw)
    env = {"te_history_month_index": 1000, "exists:most_desired_law": r["desired"],
           "te_pa_gen_od_law_n": 1 if r["desired"] and r["listed"] else 0,
           # the review of 2026-12-04: the pressure reads the Demand te_pa_orgv_turn wrote (a listed law its type may ask
           # for), and its law still open
           "te_pa_gen_od_open": r["open"],
           "te_pa_org_activism_value": r["activism"], "te_pa_org_floored_org": r["floored"] == "org",
           "te_pa_org_floored_cell": r["floored"] == "cell", "te_pa_org_ceiling_value": r["org_ceil"],
           "te_pa_cell_ceiling_value": r["cell_ceil"], "te_pa_org_harsh_towns": r["towns"],
           # the follow-up of 2026-12-04: Labor's Share reads whether its Demand is a labor law (te_pa_gen_od_labor)
           "te_pa_gen_od_labor": r["labor_law"] and r["desired"] and r["listed"],
           "owner.has_journal_entry:je_strike": r["strike_je"], "var:te_pa_bold_t": r["bold"],
           "var:te_pa_force": r["force"], "var:te_pa_posture": r["posture"], "var:te_pa_org": r["org"],
           "var:te_pa_cell": r["cell"], "exists:scope:te_pa_orgv_foe": r["foe"] is not None,
           # slice B1: the archetype (1 the Union, 2 the Vanguard or paramilitary), its stage's secrecy and militancy
           "te_pa_gen_org_arch": r["arch"], "te_pa_osa_recognizable": r["arch"] in (1, 3, 4),
           "te_pa_osa_hidden_stage": r["hidden"], "var:te_pa_mil": r["mil"]}
    if r["foe"] is not None:
        env["in:scope:te_pa_orgv_foe"] = {"var:te_pa_org": r["foe"][0], "var:te_pa_arm": r["foe"][1]}
    env["var:te_pa_ig_gov"] = 1 if r["gov"] else 0
    if r["desired"] and r["listed"]:
        env["var:te_pa_org_demand"] = 1
    for flag in ("recog", "banned"):
        if r[flag]:
            env[f"var:te_pa_org_{flag}"] = 990
    if r["case"]:
        env["var:te_pa_org_case_end"] = 1005
    for key, var in (("convict", "te_pa_org_convict_month"), ("immune", "te_pa_org_immune_until"),
                     ("sweep", "te_pa_org_sweep_until")):
        if r[key] is not None:
            env[f"var:{var}"] = r[key]
    return env, r


def goals_model(r: dict) -> dict:
    """§ 10.6's pressures, 0 to 100."""
    # A2b (§ 21.5): the most desired law must be one the organization may petition for (ORG_DEMAND_LAWS)
    out = {"demand": clamp(40 + 60 * r["activism"], 0, 100) if r["desired"] and r["listed"] and r["open"] else 0.0,
           "recog": 50.0 if r["arch"] in (1, 3, 4) and not (r["recog"] or r["banned"] or r["gov"]) else 0.0}
    if r["floored"] == "org" and r["org_ceil"] > 0:
        out["growth"] = 60 * clamp(1 - r["org"] / r["org_ceil"], 0, 1)
    elif r["floored"] == "cell" and r["cell_ceil"] > 0:
        out["growth"] = 60 * clamp(1 - r["cell"] / r["cell_ceil"], 0, 1)
    else:
        out["growth"] = 0.0
    recent = (r["case"] or (r["convict"] is not None and r["convict"] > 1000 - 36)
              or (r["immune"] is not None and r["immune"] > 1000 - 36 + 60)
              or (r["sweep"] is not None and r["sweep"] > 1000 - 36))
    out["resist"] = clamp(40 * r["banned"] + 15 * (r["posture"] == -1) + 20 * recent, 0, 100)
    # B1: Labor's Share is the Union's alone; Power (§ 10.6) the Vanguard or paramilitary's, underground or armed: its
    # militancy / 1.5
    # the follow-up of 2026-12-04: Labor's Share's 20 reads the organization's Demand (a labor law), not its movement's
    # raw most desired law
    out["share"] = clamp(10 * r["towns"] + 20 * (r["labor_law"] and r["desired"] and r["listed"]) + 30 * r["strike_je"],
                         0, 100) \
        if r["arch"] == 1 else 0.0
    out["power"] = clamp(r["mil"] / 1.5, 0, 100) if r["arch"] == 2 and r["hidden"] else 0.0
    out["defend"] = clamp(0.5 * max(r["foe"]) if r["foe"] else 0.0, 0, 100)
    return out


def weights_model(r: dict) -> dict:
    """§ 21.4, § 15: Boldness raises the Demand and Labor's Share, Force Resistance and Defend Its Own, Restrained
    Resistance; half a weight each, 0.5 to 1.5."""
    w = lambda x: clamp(x, 0.5, 1.5)  # noqa: E731
    return {"demand": w(1 + 0.5 * r["bold"]), "recog": 1.0, "growth": 1.0,
            "resist": w(1 + 0.5 * r["force"] + 0.5 * (r["posture"] == -1)), "share": w(1 + 0.5 * r["bold"]),
            "power": w(1 + 0.5 * r["force"]), "defend": w(1 + 0.5 * r["force"])}


GOALS = ("demand", "recog", "growth", "resist", "power", "share", "defend")


class GoalTest(unittest.TestCase):
    def check(self, **kw):
        env, r = goal_env(**kw)
        want_p, want_w = goals_model(r), weights_model(r)
        for g in GOALS:
            with self.subTest(goal=g, reading=kw):
                self.assertAlmostEqual(ev(f"te_pa_p_o_{g}_value", env), want_p[g], places=6)
                self.assertAlmostEqual(ev(f"te_pa_w_o_{g}_value", env), want_w[g], places=6)

    def test_the_pressures_and_weights_across_readings(self):
        for desired, gov, banned, posture, towns, labor, je in itertools.product(
                (False, True), (False, True), (False, True), (-1, 0, 1), (0, 2, 12), (False, True), (False, True)):
            self.check(desired=desired, gov=gov, banned=banned, posture=posture, towns=towns, labor_law=labor,
                       strike_je=je, bold=0.6, force=-0.4)

    def test_growth_resistance_and_defence(self):
        self.check(floored="org", org=10, org_ceil=40)
        self.check(floored="org", org=50, org_ceil=40)
        self.check(floored="org", org=10, org_ceil=0)
        self.check(floored="cell", cell=12, cell_ceil=30)
        self.check(floored="none")
        for case, convict, immune, sweep in ((True, None, None, None), (False, 980, None, None),
                                             (False, 960, None, None), (False, None, 1030, None),
                                             (False, None, 1020, None), (False, None, None, 970),
                                             (False, None, None, 960), (False, None, None, 1003)):
            self.check(case=case, convict=convict, immune=immune, sweep=sweep, posture=-1, banned=True)
        self.check(foe=(30, 10))
        self.check(foe=(10, 70), force=1.0)
        self.check(recog=True)
        self.check(bold=1.0, force=1.0, posture=-1)
        self.check(bold=-1.0, force=-1.0)
        # A2b: a most desired law outside ORG_DEMAND_LAWS gives the Demand no pressure
        self.check(listed=False)
        self.check(listed=False, labor_law=True)
        # the review of 2026-12-04: a Demand whose law its country could not move to gives it no pressure either
        self.check(open=False)

    def test_the_vanguard_or_paramilitarys_goals(self):
        # B1: no Recognition and no Labor's Share; Power underground or armed, its militancy / 1.5 to 100
        for hidden, mil, towns, labor in itertools.product((False, True), (0, 30, 90, 160), (0, 4), (False, True)):
            self.check(arch=2, hidden=hidden, mil=mil, towns=towns, labor_law=labor, strike_je=labor, force=0.6)
        self.check(arch=2, hidden=True, mil=60, foe=(40, 80))
        # the Union reads no Power, whatever its militancy
        self.check(arch=1, hidden=True, mil=90)

    def test_the_turn_scores_the_six_goals_and_takes_the_highest(self):
        body = re.sub(r"\s+", " ", block(ORGV_EFFECTS, "te_pa_orgv_choose_goal"))
        # slice C: Autonomy (307), the National organization's, scored with the rest (test_pa_orgv_c.py models it)
        for g, code in zip(GOALS[:6] + ("auton",) + GOALS[6:], (301, 302, 303, 304, 305, 306, 307, 308)):
            with self.subTest(goal=g):
                self.assertIn(f"te_pa_score_one = {{ G = o_{g} CODE = {code} }}", body)
                self.assertIn(f"te_pa_choose_held = {{ G = o_{g} CODE = {code} }}", body)
                self.assertIn(f"te_pa_choose_one = {{ G = o_{g} CODE = {code} }}", body)
        # the shared roll (te_pa_goal_chance_roll, through te_pa_score_one), no line for a change of goal
        self.assertIn("te_pa_goal_chance_roll = { G = $G$ }", block(GOALS_EFFECTS_REL, "te_pa_score_one"))
        self.assertNotIn("te_pa_ledger", body)
        self.assertIn("set_variable = { name = te_pa_goal value = local_var:te_pa_best_g }", body)


GOALS_EFFECTS_REL = "common/scripted_effects/te_pa_goals_effects.txt"


# ---------------------------------------------------------------------------
# The verb's choice (§ 21.4, § 10.7)
# ---------------------------------------------------------------------------

# § 21.4's lists, the Union's verbs in A2a in their order; a verb another slice builds is skipped.
# A2b (§ 21.4, § 21.5): the Demand and Recognition petitions head their aims' lists, Terms ends Resistance's; Sabotage
# and Assassinate join Labor's Share's, Sabotage heads Resistance's, Assassinate is Defend Its Own's. Assassinate before
# Sabotage in Labor's Share's (A2b's review, the coordinator's decision): behind it, it was never reached, since every
# firm it may aim at is one Sabotage may; its 10% roll at the turn keeps it rare.
# B1 (§ 21.4): one list a goal for both archetypes, each verb's kit gating it by archetype and flavor: Expropriate ends
# Growth's; Street Fight, Attack and Sabotage of infrastructure join Resistance's; Power's (305) the Vanguard or
# paramilitary's; Street Fight and Assassinate of a leader join Defend Its Own's.
# Slice C (§ 21.4, the National organization): Disobedience heads Resistance's and the Sabotage of a concession joins it
# before Terms; Autonomy's (307) is the National organization's, Parallel Administration first, then Disobedience, the
# Boycott of a concession, Assassinate of a leader (Power's place for it), the Sabotage of a concession, Attack and
# Sabotage of infrastructure (test_pa_orgv_c.py says why the design's order moved).
# Slice B2 (§ 13.3): the deed, violence against civilians, after Assassinate of a leader in Power's and after Street
# Fight in Defend Its Own's; its kit is by type, not by archetype and flavor (test_pa_orgv_b2.py).
VERB_LISTS = {301: ["demand", "boycott_rl", "disobey_rl", "campaign", "rally"], 302: ["recog", "rally"], 303: ["rally", "drive", "expropriate"],
              306: ["strike", "drive", "boycott", "assassinate", "sabotage"],
              304: ["disobey_rl", "disobey", "street_fight", "attack", "sabotage", "sabotage_infra", "sabotage_cn", "terms"],
              305: ["assn_leader", "deed", "attack", "sabotage", "sabotage_infra", "expropriate", "street_fight",
                    "rally"],
              307: ["parallel", "disobey", "boycott_cn", "assn_leader", "sabotage_cn", "attack", "sabotage_infra"],
              308: ["street_fight", "deed", "assassinate", "assn_leader"]}
# § 10.7's tables: the stages each verb is in the kit at, by archetype and flavor ((1, 0) the Union; (2, 1) the
# Vanguard, (2, 2) the Paramilitary, (2, 3) the Legitimist; (3, 0) the National organization, slice C; (4, 0) the
# Reform league, slice D). A verb an archetype lacks has no stage.
KINDS = ((1, 0), (2, 1), (2, 2), (2, 3), (3, 0), (4, 0))
KIT = {
    "drive": {(1, 0): {1, 2, 3}}, "strike": {(1, 0): {2, 3}}, "boycott": {(1, 0): {2}},
    "campaign": {k: {1} for k in KINDS},
    "sabotage": {(1, 0): {4}, (2, 1): {4}, (4, 0): {4}}, "assassinate": {(1, 0): {4}},
    "street_fight": {(1, 0): {4}, (2, 1): {2, 3, 4}, (2, 2): {2, 3, 4}, (2, 3): {2, 3, 4}},
    "expropriate": {(2, 1): {3, 4}}, "attack": {(2, 1): {4}, (2, 2): {4}, (2, 3): {4}, (3, 0): {4}, (4, 0): {4}},
    "sabotage_infra": {(2, 1): {4}, (3, 0): {4}},
    "assn_leader": {(2, 1): {4}, (2, 2): {4}, (2, 3): {4}, (3, 0): {4}},
    # slice C: the National organization's own (§ 10.7: Disobedience at Militant and Underground, Parallel
    # Administration at Underground and Armed, the concession's Boycott at Militant and its Sabotage at Armed)
    "disobey": {(3, 0): {2, 3}, (4, 0): {2}}, "parallel": {(3, 0): {3, 4}}, "boycott_cn": {(3, 0): {2}},
    "sabotage_cn": {(3, 0): {4}},
    # slice D: the Reform league's own (§ 10.7: the Boycott of a firm funding against its Demand at Militant;
    # Disobedience, in the capital, at Militant through the shared kit)
    "boycott_rl": {(4, 0): {2}},
}
ORGV_B_TRIGGERS = "common/scripted_triggers/te_pa_orgv_b_triggers.txt"
ORGV_C_TRIGGERS = "common/scripted_triggers/te_pa_orgv_c_triggers.txt"


def kit_holds(body, arch: int, flavor: int, stage: int) -> bool:
    """A kit trigger's tests (te_pa_v_stage, te_pa_gen_org_arch, te_pa_gen_org_flavor, AND and OR) at a reading."""
    for key, op, v in items(body):
        if key == "OR":
            ok = any(kit_holds({k: (o, x)}, arch, flavor, stage) for k, o, x in items(v))
        elif key == "AND":
            ok = kit_holds(v, arch, flavor, stage)
        else:
            got = {"te_pa_v_stage": stage, "te_pa_gen_org_arch": arch, "te_pa_gen_org_flavor": flavor}[key]
            ok = {"<=": got <= float(v), ">=": got >= float(v), "=": got == float(v)}[op]
        if not ok:
            return False
    return True


class VerbChoiceTest(unittest.TestCase):
    def test_each_goals_list_in_its_order(self):
        act = block(ORGV_EFFECTS, "te_pa_orgv_act")
        # the goals' lists, before the fallback's (te_pa_orgv_fallback's body, written at the act's end)
        act = act[:act.index("NOT = { local_var:te_pa_orgv_done ?= 1 }")]
        branches = re.findall(r"var:te_pa_goal \?= (\d+) \}(.*?)(?=(?:else_if|\Z))", act, re.S)
        got = {int(code): re.findall(r"te_pa_orgv_try = \{ V = (\w+) \}", body) for code, body in branches}
        self.assertEqual(got, VERB_LISTS)
        # one verb a turn: each try stands down once one has acted
        try_ = re.sub(r"\s+", " ", block(ORGV_EFFECTS, "te_pa_orgv_try"))
        self.assertIn("NOT = { local_var:te_pa_orgv_done ?= 1 } te_pa_orgv_can_$V$ = yes", try_)
        self.assertIn("set_local_variable = { name = te_pa_orgv_done value = 1 }", try_)
        # the turn calls it once, after the goal
        turn = re.sub(r"\s+", " ", block(ORGV_EFFECTS, "te_pa_orgv_turn"))
        self.assertLess(turn.index("te_pa_orgv_choose_goal = yes"), turn.index("te_pa_orgv_act = yes"))
        self.assertIn("te_pa_gen_org_arch = 1", turn)
        # A1b's turn calls it in place of its Rally
        osa = re.sub(r"\s+", " ", block("common/scripted_effects/te_pa_osa_effects.txt", "te_pa_org_turn"))
        self.assertIn("te_pa_orgv_turn = yes", osa)
        self.assertNotIn("te_pa_spend_funds = { AMOUNT = te_pa_orgv_rally_value USE = other }", osa)

    def test_the_kit_by_stage(self):
        trig = {**parse(ORGV_TRIGGERS), **parse(ORGV_B_TRIGGERS), **parse(ORGV_C_TRIGGERS)}
        for verb, by_kind in KIT.items():
            body = trig[f"te_pa_orgv_kit_{verb}"][1]
            for arch, flavor in KINDS:
                got = {stage for stage in (1, 2, 3, 4) if kit_holds(body, arch, flavor, stage)}
                with self.subTest(verb=verb, arch=arch, flavor=flavor):
                    self.assertEqual(got, by_kind.get((arch, flavor), set()))
            rel = next(f for f in (ORGV_TRIGGERS, ORGV_B_TRIGGERS, ORGV_C_TRIGGERS)
                       if f"te_pa_orgv_can_{verb}" in parse(f))
            with self.subTest(can=verb):
                self.assertIn(f"te_pa_orgv_kit_{verb} = yes", block(rel, f"te_pa_orgv_can_{verb}"))
        # Hold Back (A1b) bars Strike and Boycott; a Strike waits for its own to end
        for verb in ("strike", "boycott"):
            self.assertIn("te_pa_osa_holding_back = no", block(ORGV_TRIGGERS, f"te_pa_orgv_can_{verb}"))
        self.assertIn("te_pa_orgv_v_strike <= te_history_month_index", block(ORGV_TRIGGERS, "te_pa_orgv_can_strike"))

    def test_the_harshest_town_is_the_strongest_harsh_one(self):
        pick = re.sub(r"\s+", " ", block(ORGV_EFFECTS, "te_pa_orgv_pick"))
        self.assertIn("ordered_company = { limit = { te_pa_orgv_tgt_$WHO$ = yes } order_by = te_pa_v_town position = 0", pick)
        self.assertIn("te_pa_holds_harsh_town = yes", block(ORGV_TRIGGERS, "te_pa_orgv_tgt_town"))
        self.assertIn("te_pa_rv_pressable = { H = town }", block(ORGV_TRIGGERS, "te_pa_orgv_tgt_drive"))


# ---------------------------------------------------------------------------
# The firms' hooks (§ 11.1, § 21.8, § 21.15)
# ---------------------------------------------------------------------------

# Each hook's site: (file, definition, WHAT).
HOOK_SITES = [
    (WF_EFFECTS, "te_pa_welfare_paid", "welfare"),
    (WF_EFFECTS, "te_pa_do_strikebreak", "sb_secret"),
    (WF_EFFECTS, "te_pa_do_strikebreak", "sb_open"),
    (WF_EFFECTS, "te_pa_bloodshed", "blood"),
    (WF_EFFECTS, "te_pa_sa_troops", "troops"),
    (WF_EFFECTS, "te_pa_sa_arbitrate", "arbitrate"),
    (WF_EFFECTS, "te_pa_sa_break_town", "break"),
    (WF_EFFECTS, "te_pa_labor_case_verdict", "case_won"),
    (FV_EFFECTS, "te_pa_fv_req_peace", "peace"),
    # P3: a new company town on request pays a year's welfare in the asked state, the welfare verb's yield (a move
    # pays none)
    ("common/scripted_effects/te_pa_hreq_effects.txt", "te_pa_hr_do_htown", "welfare"),
]


class HookTest(unittest.TestCase):
    def test_each_site_is_one_call_and_the_calls_are_these(self):
        found = []
        for path in sorted((ROOT / "common").rglob("*.txt")) + sorted((ROOT / "events").rglob("*.txt")):
            code = "\n".join(ln.split("#", 1)[0] for ln in path.read_text(encoding="utf-8-sig").splitlines())
            for m in re.finditer(r"te_pa_org_hit = \{ WHAT = (\w+) \}", code):
                found.append((path.name, m.group(1)))
        self.assertEqual(sorted(found), sorted((Path(f).name, w) for f, _d, w in HOOK_SITES))
        for rel, name, what in HOOK_SITES:
            with self.subTest(site=name, what=what):
                self.assertEqual(block(rel, name).count(f"te_pa_org_hit = {{ WHAT = {what} }}"), 1)
                self.assertIn(f"te_pa_org_hit_{what} = {{", text(ORGV_EFFECTS))

    def test_the_hooks_write_nothing_on_the_firm(self):
        fx = parse(ORGV_EFFECTS)
        hooks = [n for n in fx if n.startswith(("te_pa_org_hit", "te_pa_orgv_sb_", "te_pa_orgv_griev",
                                                "te_pa_orgv_outrage"))]
        self.assertGreaterEqual(len(hooks), 12)
        for name in hooks:
            body = re.sub(r"\s+", " ", block(ORGV_EFFECTS, name))
            with self.subTest(hook=name):
                # the firm is a saved scope, read (a limit's has_variable, a value's var), never entered to write
                for m in re.finditer(r"scope:te_pa_hit_firm = \{([^{}]*)\}", body):
                    self.assertNotRegex(m.group(1), r"set_variable|change_variable|remove_variable|_set =")
                self.assertNotIn("te_pa_row_sync", body)
                self.assertNotIn("te_pa_ledger", body)

    def test_what_each_hook_does(self):
        def body(name):
            return re.sub(r"\s+", " ", block(ORGV_EFFECTS, name))
        self.assertIn("name = te_pa_org_mild_until value = te_pa_orgv_mild_end", body("te_pa_org_hit_welfare"))
        self.assertIn("KNOWN = 1", body("te_pa_org_hit_sb_open"))
        self.assertIn("KNOWN = 0", body("te_pa_org_hit_sb_secret"))
        sb = body("te_pa_orgv_sb_hit")
        # (holding requests step 4: its local at the firm's seat takes the press first where one stands with room below
        # the cap, the rest spilling onto the open body, the open body otherwise; test_pa_locals.py's VerbTest)
        sb = re.sub(r"\s+", " ", re.sub(r"#[^\n]*", "", block(ORGV_EFFECTS, "te_pa_orgv_sb_hit")))
        org = sb[sb.index("limit = { te_pa_org_floored_org = yes }"):sb.index("limit = { te_pa_org_floored_cell = yes }")]
        press = org.index("te_pa_gen_lc_do = { DO = te_pa_lc_sb_mv }")
        done = org.index("if = { limit = { has_variable = te_pa_lc_sb_done } remove_variable = te_pa_lc_sb_done")
        spill = org.index("if = { limit = { te_pa_lc_v_sb_rest > 0 } te_pa_rv_set = { H = org TO = te_pa_lc_rv_after_spill")
        self.assertLess(press, done)
        self.assertLess(done, spill)
        self.assertIn("set_variable = { name = te_pa_lc_sb_known value = $KNOWN$ }", org[:press])
        self.assertIn("set_variable = { name = te_pa_rv_org_known value = $KNOWN$ }", org[spill:])
        self.assertIn("remove_variable = te_pa_lc_sb_rest } else = { te_pa_orgv_sb_press = { H = org KNOWN = $KNOWN$ } }",
                      org[spill:])
        self.assertIn("limit = { te_pa_org_floored_cell = yes } te_pa_orgv_sb_press = { H = cell KNOWN = $KNOWN$ }", sb)
        self.assertIn("te_pa_orgv_outrage = { TO = te_pa_orgv_outrage_after_sb }", sb)
        press = body("te_pa_orgv_sb_press")
        self.assertIn("te_pa_rv_set = { H = $H$ TO = te_pa_orgv_rv_after_sb WHY = in }", press)
        self.assertIn("name = te_pa_rv_$H$_by value = scope:te_pa_hit_firm", press)
        blood = body("te_pa_org_hit_blood")
        self.assertIn("te_pa_orgv_griev_violence = { BY = te_pa_orgv_blood_griev }", blood)
        self.assertIn("TO = te_pa_orgv_outrage_after_blood", blood)
        troops = body("te_pa_org_hit_troops")
        for need in ("te_pa_orgv_griev_violence = { BY = te_pa_orgv_troops_griev }",
                     "name = te_pa_org_repress_pts value = te_pa_orgv_repress_after_troops",
                     "te_pa_favor_set = { BY = te_pa_fv_by_otroops WHY = lost }"):
            self.assertIn(need, troops)
        for what, k in (("arbitrate", "arb"), ("break", "break"), ("case_won", "case"), ("peace", "peace")):
            self.assertIn(f"te_pa_orgv_hit_favor = {{ K = {k} }}", body(f"te_pa_org_hit_{what}"))
            self.assertNotIn("te_pa_favor_set", body(f"te_pa_org_hit_{what}"))
        self.assertIn("name = te_pa_org_peace_until value = scope:te_pa_hit_firm.var:te_pa_fv_peace_until",
                      body("te_pa_org_hit_peace"))

    def test_the_hooks_sizes(self):
        for old, want in ((0, 5), (12, 17), (28, 30), (30, 30)):
            self.assertEqual(ev("te_pa_orgv_rv_after_sb", {"te_pa_rv_v_old": old}), want)
        for outrage, sb, blood in ((None, 5, 10), (10, 15, 20), (24, 29, 30), (30, 30, 30)):
            env = {} if outrage is None else {"var:te_pa_org_outrage": outrage}
            with self.subTest(outrage=outrage):
                self.assertEqual(ev("te_pa_orgv_outrage_after_sb", env), sb)
                self.assertEqual(ev("te_pa_orgv_outrage_after_blood", env), blood)
        self.assertEqual(ev("te_pa_orgv_repress_after_troops", {}), 5)
        self.assertEqual(ev("te_pa_orgv_repress_after_troops", {"var:te_pa_org_repress_pts": 7}), 12)
        self.assertEqual(ev("te_pa_fv_by_otroops", {}), -5)
        self.assertEqual(ev("te_pa_orgv_mild_end", {"te_history_month_index": 1000}), 1012)

    def test_hardship_eases_while_its_marks_run(self):
        env = {"te_pa_gen_org_arch": 1, "te_pa_gen_org_flavor": 0, "var:te_pa_cycle": -1, "te_pa_org_harsh_towns": 2,
               "te_history_month_index": 1000}
        cases = (({}, 9), ({"var:te_pa_org_mild_until": 1005}, 7), ({"var:te_pa_org_peace_until": 1001}, 7),
                 ({"var:te_pa_org_mild_until": 1005, "var:te_pa_org_peace_until": 1060}, 5),
                 ({"var:te_pa_org_mild_until": 1000}, 9))
        for extra, want in cases:
            with self.subTest(marks=extra):
                self.assertEqual(ev("te_pa_ml_hardship_value", {**env, **extra}), want)
        # held to 0 (no towns, no slump, both easings)
        self.assertEqual(ev("te_pa_ml_hardship_value", {**env, "var:te_pa_cycle": 0, "te_pa_org_harsh_towns": 0,
                                                       "var:te_pa_org_mild_until": 1005,
                                                       "var:te_pa_org_peace_until": 1005}), 0)


class HookLimitTest(unittest.TestCase):
    """A2a's review, decided by the coordinator and the owner (2026-12-02): the hooks' Favor once in twelve months a
    kind, the Grievance of the chain's violence at most te_pa_orgv_vgr_cap in a window of twelve months, and nothing
    on a frozen Union."""

    @staticmethod
    def body(name):
        return re.sub(r"\s+", " ", block(ORGV_EFFECTS, name))

    @staticmethod
    def since_12(month):
        return ev("te_pa_osa_since_12", {"te_history_month_index": month})

    def test_favor_from_a_kind_of_hook_comes_once_in_twelve_months(self):
        fav = self.body("te_pa_orgv_hit_favor")
        self.assertIn("OR = { NOT = { has_variable = te_pa_org_$K$_fv_month } "
                      "var:te_pa_org_$K$_fv_month <= te_pa_osa_since_12 }", fav)
        self.assertLess(fav.index("te_pa_favor_set = { BY = te_pa_orgv_hit_fv WHY = earned }"),
                        fav.index("name = te_pa_org_$K$_fv_month value = te_history_month_index"))
        self.assertNotIn("custom_tooltip", fav)
        self.assertNotIn("te_pa_ledger", fav)

        def run(hooks):
            """hooks: (month, kind); the Favor earned, by the script's rule (te_pa_orgv_hit_favor)."""
            stamps, earned = {}, 0
            for month, kind in hooks:
                if kind not in stamps or stamps[kind] <= self.since_12(month):
                    earned += fig("te_pa_orgv_hit_fv")
                    stamps[kind] = month
            return earned

        # ten arbitrations in a year earn 5, the coordinator's case
        self.assertEqual(run([(1000 + i, "arb") for i in range(10)]), 5)
        # a year after the first, the next earns again; eleven months after it does not
        self.assertEqual(run([(1000, "arb"), (1011, "arb"), (1012, "arb")]), 10)
        # each kind keeps its own year
        self.assertEqual(run([(1000, "arb"), (1001, "break"), (1002, "case"), (1003, "peace"), (1004, "arb")]), 20)
        # the four stamps are lasting month stamps on the record (mirrored, moved at a resume)
        for k in ("arb", "break", "case", "peace"):
            self.assertIn(f"te_pa_org_{k}_fv_month", cfg.MA_MONTH_STAMPS)
            self.assertIn(f"te_pa_org_{k}_fv_month", cfg.MA_MIRROR_FIELDS)

    def violence(self, events, years_fade=()):
        """events: (month, BY) in order; fades: the months a turn fades Grievance. Returns Grievance, by the script's
        rule (te_pa_orgv_griev_violence, te_pa_orgv_vgr_room, te_pa_griev_fade_year)."""
        griev, win, pts = 0.0, None, 0.0
        timeline = sorted([(m, 0, by) for m, by in events] + [(m, 1, None) for m in years_fade])
        for month, what, by in timeline:
            if what == 1:
                griev *= 1 - fig("te_pa_griev_fade")
                continue
            if win is None or win <= self.since_12(month):
                win, pts = month, 0.0
            room = ev("te_pa_orgv_vgr_room", {"var:te_pa_org_vgr_pts": pts})
            take = min(by, room)
            if take > 0:
                griev += take
                pts += take
        return griev

    def test_the_violences_grievance_is_held_to_its_cap_in_a_year(self):
        v = self.body("te_pa_orgv_griev_violence")
        self.assertIn("OR = { NOT = { has_variable = te_pa_org_vgr_month } "
                      "var:te_pa_org_vgr_month <= te_pa_osa_since_12 }", v)
        self.assertIn("name = te_pa_org_vgr_month value = te_history_month_index "
                      "} set_variable = { name = te_pa_org_vgr_pts value = 0 }", v)
        # BY held to the room left, added to Grievance and to the window's points alike (the room reads only the
        # points, which the first add leaves as they were); no staged variable, as a button's hover walks the hook
        self.assertIn("if = { limit = { te_pa_orgv_vgr_room > 0 }", v)
        self.assertIn("change_variable = { name = te_pa_griev add = { value = $BY$ max = te_pa_orgv_vgr_room } } "
                      "change_variable = { name = te_pa_org_vgr_pts add = { value = $BY$ max = te_pa_orgv_vgr_room } }", v)
        self.assertLess(v.index("name = te_pa_org_vgr_pts value = 0"), v.index("te_pa_orgv_vgr_room > 0"))
        self.assertNotIn("set_variable = { name = te_pa_orgv_", v)
        self.assertEqual(fig("te_pa_orgv_vgr_cap"), 3)
        for pts, room in ((0, 3), (2, 1), (3, 0), (5, 0)):
            self.assertEqual(ev("te_pa_orgv_vgr_room", {"var:te_pa_org_vgr_pts": pts}), room)
        self.assertEqual(ev("te_pa_orgv_vgr_room", {}), 3)
        blood, troops = fig("te_pa_orgv_blood_griev"), fig("te_pa_orgv_troops_griev")
        self.assertEqual((blood, troops), (2, 1))
        # one year of five bloodsheds and three Send Troops adds 3 (it would have added 13)
        year = [(1000 + i, blood) for i in range(5)] + [(1005 + i, troops) for i in range(3)]
        self.assertEqual(self.violence(year), 3)
        # only bloodshed and Send Troops go through it; the deliberate acts add in full by their own change_variable
        self.assertEqual(sorted(n for n in parse(ORGV_EFFECTS) if "te_pa_orgv_griev_violence = {" in
                                re.sub(r"\s+", " ", block(ORGV_EFFECTS, n))),
                         ["te_pa_org_hit_blood", "te_pa_org_hit_troops"])
        breach = re.sub(r"\s+", " ", block("common/scripted_effects/te_pa_osa_effects.txt", "te_pa_osa_breach_if"))
        self.assertIn("change_variable = { name = te_pa_griev add = te_pa_osa_breach_griev }", breach)
        self.assertNotIn("te_pa_orgv_griev_violence", breach)
        # a broken pledge in a capped year still adds its 2
        capped = self.violence(year)
        self.assertEqual(capped + ev("te_pa_osa_breach_griev", {}), 5)
        # the term from Grievance has no ceiling: six a point at any level
        for g in (3, 5, 13.6, 40):
            self.assertAlmostEqual(ev("te_pa_ml_griev_value", {"var:te_pa_griev": g}), 6 * g)

    def test_five_years_of_violence_climb_but_one_year_cannot_arm_a_union(self):
        """The owner, 2026-12-02: repeated bloodshed year after year keeps climbing; a single terrible year cannot
        carry a Union from Moderate to Armed by itself. A Union of its base alone (labor 10; its lines 30, 55, 80)."""
        base = cfg.ORG_BASE["movement_labor"]
        lines = cfg.ORG_LINES[("union", None)]
        blood, troops = fig("te_pa_orgv_blood_griev"), fig("te_pa_orgv_troops_griev")

        def stage(mil):
            return 1 + sum(mil >= line for line in lines)

        events, fades = [], []
        for y in range(5):
            m = 1000 + 12 * y
            events += [(m + i, blood) for i in range(5)] + [(m + 5 + i, troops) for i in range(3)]
            fades.append(m + 11)
        one = self.violence(events[:8], fades[:1])
        self.assertAlmostEqual(one, 3 * 0.95)
        self.assertEqual(stage(base + ev("te_pa_ml_griev_value", {"var:te_pa_griev": 3})), 1)   # 28: Moderate
        five = self.violence(events, fades)
        # 3 a year, each turn keeping 95%: 3 x (0.95 + 0.95^2 + ... + 0.95^5)
        self.assertAlmostEqual(five, sum(3 * 0.95 ** k for k in range(1, 6)))
        self.assertAlmostEqual(five, 12.894, places=3)
        mil = base + ev("te_pa_ml_griev_value", {"var:te_pa_griev": five})
        self.assertAlmostEqual(mil, 87.37, places=2)
        self.assertEqual(stage(mil), 4)   # Armed, by its fifth year
        # the year by year: 27.1 Moderate, 43.3 Militant, 58.8 Underground, 73.4 Underground, 87.4 Armed
        by_year = [base + 6 * self.violence(events[:8 * (y + 1)], fades[:y + 1]) for y in range(5)]
        self.assertEqual([stage(m) for m in by_year], [1, 2, 3, 3, 4])
        # the window opens at its first entry, so two windows meeting can hold twice the cap in two months: 6 points,
        # 46 militancy, Militant; still not Armed from Moderate in a year
        join = self.violence([(1000, troops), (1010, blood), (1011, blood), (1012, blood), (1013, blood)])
        self.assertEqual(join, 6)
        self.assertEqual(stage(base + 6 * join), 2)
        self.assertEqual({"te_pa_org_vgr_month", "te_pa_org_vgr_pts"} <= set(cfg.MA_MIRROR_FIELDS), True)
        self.assertIn("te_pa_org_vgr_month", cfg.MA_MONTH_STAMPS)
        self.assertNotIn("te_pa_org_vgr_pts", cfg.MA_MONTH_STAMPS)

    def test_a_frozen_union_takes_nothing_from_the_hooks(self):
        hit = self.body("te_pa_org_hit")
        self.assertIn("limit = { te_pa_orgv_union = yes te_pa_org_frozen = no } te_pa_org_hit_$WHAT$ = yes", hit)


class TurnAndStrikeTest(unittest.TestCase):
    """A2a's review, decided by the coordinator (2026-12-02): a verb that cannot be paid for leaves the turn to the next,
    a strike's mark ends when its state changes hands or is deleted, a secret strike and an unknown press are described
    without their author, and a revolution lets a town's organization author go."""

    @staticmethod
    def body(name):
        return re.sub(r"\s+", " ", block(ORGV_EFFECTS, name))

    def test_a_verb_that_cannot_be_paid_for_leaves_the_turn(self):
        t = self.body("te_pa_orgv_try")
        self.assertLess(t.index("set_variable = { name = te_pa_spent value = 0 }"), t.index("te_pa_orgv_do_$V$ = yes"))
        # B1: and the turn's verb kept by its name for the March's test (te_pa_orgv_may_march)
        self.assertIn("te_pa_orgv_do_$V$ = yes if = { limit = { var:te_pa_spent ?= 1 } "
                      "set_local_variable = { name = te_pa_orgv_done value = 1 } "
                      "set_local_variable = { name = te_pa_orgv_did_$V$ value = 1 } }", t)
        self.assertEqual(t.count("te_pa_orgv_done value = 1"), 1)
        # each verb pays through the firms' one spender, which sets te_pa_spent 1 or 0
        for v in ("drive", "strike", "boycott_hit"):
            self.assertIn("te_pa_spend_funds = {", self.body(f"te_pa_orgv_do_{v}" if v != "boycott_hit"
                                                              else "te_pa_orgv_boycott_hit"))
        # the Union's Boycott and the Reform league's (slice D) are one hit on the firm each picks, by its own line
        self.assertIn("te_pa_orgv_boycott_hit = { LINE = 404 }", self.body("te_pa_orgv_do_boycott"))
        self.assertIn("te_pa_orgv_boycott_hit = { LINE = 444 }", self.body("te_pa_orgv_do_boycott_rl"))
        self.assertIn("te_pa_campaign_spend = { SIZE = full }", self.body("te_pa_orgv_do_campaign"))
        self.assertIn("te_pa_spend_funds = { AMOUNT = te_pa_orgv_rally_value USE = other }",
                      re.sub(r"\s+", " ", block("common/scripted_effects/te_pa_orgv_effects.txt", "te_pa_orgv_do_rally")))

    def test_a_strikes_mark_ends_when_its_state_changes_hands(self):
        self.assertIn("name = te_pa_st_strike_by value = scope:te_pa_home", self.body("te_pa_orgv_do_strike"))
        ours = re.sub(r"\s+", " ", block(ORGV_TRIGGERS, "te_pa_orgv_strike_ours"))
        self.assertEqual(ours.strip(), "has_variable = te_pa_st_strike_by exists = var:te_pa_st_strike_by "
                                       "exists = owner owner = var:te_pa_st_strike_by")
        mon = self.body("te_pa_orgv_strike_state_monthly")
        self.assertIn("limit = { var:te_pa_st_strike_until > te_history_month_index te_pa_orgv_strike_ours = yes }", mon)
        self.assertIn("te_pa_drop = { VAR = te_pa_st_strike_by }", mon)
        # the index's prune (te_pa_orgv_strike_states_prune's body) runs after the month's own drop from it
        self.assertLess(mon.index("remove_list_global_variable = { name = te_pa_orgv_strike_states target = this }"),
                        mon.index("clear_global_variable_list = te_pa_orgv_strike_states"))
        prune = self.body("te_pa_orgv_strike_state_monthly")
        self.assertIn("NOT = { exists = this }", prune)
        self.assertIn("limit = { exists = this } add_to_temporary_list = te_pa_orgv_live_states", prune)
        self.assertLess(prune.index("clear_global_variable_list = te_pa_orgv_strike_states"),
                        prune.index("every_in_list = { list = te_pa_orgv_live_states"))
        self.assertIn("limit = { exists = this } remove_modifier = te_pa_org_strike "
                      "remove_modifier = te_pa_org_strike_secret",
                      re.sub(r"\s+", " ", block("common/scripted_effects/te_pa_osa_effects.txt", "te_pa_osa_teardown")))
        # the strike's quarter (te_pa_orgv_strike_quarter's body, written into te_pa_org_quarter)
        q = re.sub(r"\s+", " ", block("common/scripted_effects/te_pa_org_effects.txt", "te_pa_org_quarter"))
        self.assertIn("NOT = { exists = var:te_pa_org_strike_at }", q)
        self.assertIn("AND = { exists = var:te_pa_org_strike_at var:te_pa_org_strike_at = "
                      "{ NOT = { owner ?= scope:te_pa_home } } }", q)
        self.assertIn("has_variable = te_pa_org_strike_at",
                      re.sub(r"\s+", " ", block("common/scripted_effects/te_pa_org_effects.txt", "te_pa_org_quarter")))

    def test_a_secret_strike_is_described_without_its_author(self):
        strike = self.body("te_pa_orgv_do_strike")
        self.assertIn("if = { limit = { scope:te_pa_orgv_mv = { te_pa_org_covert_cell = yes } } "
                      "set_variable = { name = te_pa_st_strike_known value = 0 } } else = { "
                      "set_variable = { name = te_pa_st_strike_known value = 1 } }", strike)
        mon = self.body("te_pa_orgv_strike_state_monthly")
        self.assertIn("remove_modifier = te_pa_org_strike remove_modifier = te_pa_org_strike_secret", mon)
        self.assertIn("if = { limit = { var:te_pa_st_strike_known ?= 0 } add_modifier = { name = te_pa_org_strike_secret "
                      "multiplier = var:te_pa_st_strike_mult } } else = { add_modifier = { name = te_pa_org_strike "
                      "multiplier = var:te_pa_st_strike_mult } }", mon)
        self.assertIn("te_pa_drop = { VAR = te_pa_st_strike_known }", mon)
        reveal = self.body("te_pa_orgv_reveal_cell")
        self.assertIn("var:te_pa_org_strike_at = { if = { limit = { var:te_pa_st_strike_known ?= 0 } "
                      "set_variable = { name = te_pa_st_strike_known value = 1 } } }", reveal)
        loc = (ROOT / "localization/english/te_miscellaneous_l_english.yml").read_text(encoding="utf-8-sig")
        secret = re.search(r'^ te_pa_org_strike_secret_desc:0 "(.*)"$', loc, re.M).group(1)
        self.assertNotRegex(secret.lower(), r"organization|movement|union")
        # the town card's hover: "a rival firm" only where the row names a firm the label names too
        tt = re.search(r'^ te_pa_rv_card_town_tt:0 "(.*)"$', loc, re.M).group(1)
        self.assertTrue(tt.startswith("[SelectLocalization( And( ScriptContainer.HasVariable('te_pa_r_rv_town_by'), "
                                      "ScriptContainer.MakeScope.Var('te_pa_r_rv_town_by').GetCompany.IsValid ), "
                                      "'te_pa_rv_card_town_who_firm', 'te_pa_rv_card_town_who_anon' )]"))
        self.assertNotIn("rival firm", tt)
        anon = re.search(r'^ te_pa_rv_card_town_who_anon:0 "(.*)"$', loc, re.M).group(1)
        self.assertNotRegex(anon.lower(), r"firm|organization|movement")

    def test_a_revolution_lets_a_towns_organization_author_go(self):
        un = self.body("te_pa_orgv_cw_unname")
        self.assertIn("OR = { NOT = { exists = var:te_pa_rv_town_by } te_pa_rv_by_org = { H = town } }", un)
        self.assertLess(un.index("has_variable = te_pa_rv_town_by"), un.index("te_pa_rv_by_org"))
        repair = re.sub(r"\s+", " ", block("common/scripted_effects/te_pa_core_effects.txt",
                                            "te_pa_repair_after_civil_war"))
        self.assertIn("te_pa_org_took_power_note = yes te_pa_orgv_cw_unname = yes", repair)


class StrikeSeatLineTest(unittest.TestCase):
    """#2300: org_strike_seat's first line (2026-12-02) printed its figures through ScriptValue reads of values that read
    saved scopes, which a debug_log can't see (rise the raw Labor Peace, expected 0, the firm blank) under a sound OK.
    Its lines now read only globals the check staged, and name the country from the country's own scope."""

    STAGED = {"te_pa_sc_strike_type": "var:te_pa_g_type", "te_pa_sc_strike_before": "scope:te_pa_orgv_sc_before",
              "te_pa_sc_strike_rise": "te_pa_orgv_sc_rise", "te_pa_sc_strike_exp": "te_pa_orgv_sc_expected"}

    def test_the_lines_read_only_the_globals_staged_before_them(self):
        body = block(ORGV_EFFECTS, "te_pa_orgv_selfcheck_strike")
        lines = list(re.finditer(r'debug_log = "([^"]*)"', body))
        self.assertEqual(len(lines), 2)
        for m in lines:
            with self.subTest(line=m.group(1)[:40]):
                self.assertNotIn("ScriptValue(", m.group(1))
                self.assertNotIn("SCOPE.", m.group(1))
                self.assertEqual(set(re.findall(r"GetGlobalVariable\('(\w+)'\)", m.group(1))), set(self.STAGED))
                self.assertIn("country=[THIS.GetCountry.GetTagName]", m.group(1))
        self.assertEqual(len(re.findall(r'owner = \{\s*debug_log = "', body)), 2)
        for name, source in self.STAGED.items():
            with self.subTest(name=name):
                self.assertLess(body.index(f"set_global_variable = {{ name = {name} value = {source} }}"),
                                lines[0].start())
                self.assertGreater(body.index(f"remove_global_variable = {name}"), lines[1].end())

    def test_the_judgment_is_unchanged_and_one_marker_arms_and_spends_it(self):
        flat = re.sub(r"\s+", " ", block(ORGV_EFFECTS, "te_pa_orgv_selfcheck_strike"))
        self.assertIn("te_pa_orgv_sc_expected > 0 scope:te_pa_orgv_sc_before > 0 "
                      "te_pa_p_labor_value < te_pa_pressure_max", flat)
        self.assertIn("te_pa_orgv_sc_gap > -0.01 te_pa_orgv_sc_gap < 0.01", flat)
        self.assertEqual(set(re.findall(r"global_variable = \{?\s*(?:name = )?(te_pa_sc_org_strike\w*)",
                                        text(ORGV_EFFECTS))), {"te_pa_sc_org_strike_2"})


# ---------------------------------------------------------------------------
# The rivals' keys for an organization's holdings (§ 21.8), and the firms' four unchanged
# ---------------------------------------------------------------------------

def rv_cut_model(pressure, bare):
    """The firms' rule (issue #2160): the pressure, held to the ceiling before pressure less the floor 10, 0 to 30."""
    return clamp(pressure, 0, clamp(bare - 10, 0, 30))


class RivalsKeyTest(unittest.TestCase):
    def test_org_and_cell_take_the_firms_rule(self):
        for h in ("org", "cell"):
            for bare, pressure in itertools.product((0, 5, 15, 40, 60, 100), (0, 5, 10, 30)):
                env = {f"te_pa_{h}_ceiling_bare": bare}
                if pressure:
                    env[f"var:te_pa_rv_{h}"] = pressure
                with self.subTest(holding=h, bare=bare, pressure=pressure):
                    cut = ev(f"te_pa_rv_cut_{h}", env)
                    self.assertEqual(cut, rv_cut_model(pressure, bare))
                    self.assertEqual(ev(f"te_pa_{h}_ceiling_value", env), bare - cut)
        # each ceiling reads its own cut and nothing else of the rivals', and the bare ceiling none (no loop)
        org_values = text("common/script_values/te_pa_org_values.txt")
        for h in ("org", "cell"):
            body = re.sub(r"\s+", " ", block("common/script_values/te_pa_org_values.txt", f"te_pa_{h}_ceiling_value"))
            self.assertEqual(body.strip(), f"value = te_pa_{h}_ceiling_bare subtract = te_pa_rv_cut_{h}")
            self.assertNotIn("te_pa_rv_", block("common/script_values/te_pa_org_values.txt", f"te_pa_{h}_ceiling_bare"))
        self.assertIn("te_pa_arm_ceiling_value", org_values)

    def test_a_firms_cuts_are_the_four_it_had(self):
        """No firm value changed: each of the firms' four cuts and ceilings reads its own pressure as before, so a firm
        no Union presses reads what it read (and a Union's Drive writes the same field a rival's press does)."""
        for h in ("cartel", "press", "town", "lab"):
            for bare, pressure in itertools.product((0, 15, 40, 100), (0, 10, 30)):
                env = {f"te_pa_{h}_ceiling_bare": bare}
                if pressure:
                    env[f"var:te_pa_rv_{h}"] = pressure
                with self.subTest(holding=h, bare=bare, pressure=pressure):
                    self.assertEqual(ev(f"te_pa_rv_cut_{h}", env), rv_cut_model(pressure, bare))

    def test_the_fade_runs_at_its_turn_and_the_wing_reads_no_rivals_field(self):
        turn = re.sub(r"\s+", " ", block("common/scripted_effects/te_pa_osa_effects.txt", "te_pa_org_turn"))
        for h in ("org", "cell"):
            self.assertIn(f"te_pa_orgv_rv_fade = {{ H = {h} }}", turn)
            for why in ("in", "fade"):
                self.assertIn(f"te_pa_rv_tally = {{ K = rv_{h}_{why} }}", turn)
        self.assertIn("te_pa_rv_set = { H = $H$ TO = te_pa_rv_after_fade WHY = fade }",
                      re.sub(r"\s+", " ", block(ORGV_EFFECTS, "te_pa_orgv_rv_fade")))
        self.assertIn("te_pa_orgv_rv_fade = { H = org }", block("common/scripted_effects/te_pa_osa_effects.txt", "te_pa_org_turn"))
        zero = re.sub(r"\s+", " ", block("common/scripted_effects/te_pa_org_effects.txt", "te_pa_org_h_zero"))
        self.assertNotIn("te_pa_strength_drop", zero)
        self.assertIn("te_pa_org_rv_drop_$H$ = yes", zero)
        self.assertEqual(block("common/scripted_effects/te_pa_org_effects.txt", "te_pa_org_rv_drop_arm").strip(), "")
        for path in sorted((ROOT / "common").rglob("*.txt")):
            with self.subTest(file=path.name):
                self.assertNotRegex(path.read_text(encoding="utf-8-sig"), r"\bte_pa_rv_arm\b")


# ---------------------------------------------------------------------------
# A firm's Labor Peace (te_pa_p_labor_value): the old formula wherever no strike runs at its seat
# ---------------------------------------------------------------------------

def labor_base_model(r: dict) -> float:
    """te_pa_p_labor_value as it stood before A2a: (unrest + law + 30 under vanilla's Strike entry + the harsh town's)
    x the staff band x the labor factor, held to 0 to 100."""
    raw = r["unrest"] + r["law"] + (30 if r["je"] else 0) + r["harsh"]
    return clamp(raw * r["staff"] * r["factor"], 0, 100)


def labor_env(r: dict, mark=None) -> dict:
    env = {"te_pa_p_labor_unrest": r["unrest"], "te_pa_p_labor_law": r["law"], "te_pa_p_labor_harsh": r["harsh"],
           "te_pa_p_labor_staff_factor": r["staff"], "te_pa_p_labor_factor": r["factor"],
           "owner.has_journal_entry:je_strike": r["je"], "te_history_month_index": 1000,
           "exists:var:te_pa_seat": True, "in:var:te_pa_seat": {"te_history_month_index": 1000}}
    if mark is not None:
        until, pts = mark
        env["in:var:te_pa_seat"].update({"var:te_pa_st_strike_until": until, "var:te_pa_st_strike_pts": pts})
    return env


class LaborPeaceTest(unittest.TestCase):
    READINGS = [dict(unrest=u, law=law, je=je, harsh=h, staff=s, factor=f)
                for u, law, je, h, s, f in itertools.product((0, 22.5, 60), (0, 30), (False, True), (0, 12),
                                                              (0.75, 1, 1.25), (0, 0.5, 1))]

    def test_a_firm_with_no_strike_at_its_seat_reads_the_old_formula(self):
        for r in self.READINGS:
            with self.subTest(r=r):
                self.assertAlmostEqual(ev("te_pa_p_labor_value", labor_env(r)), labor_base_model(r), places=6)
                # a mark run out reads as none; a firm with no seat as none
                self.assertAlmostEqual(ev("te_pa_p_labor_value", labor_env(r, (1000, 20))), labor_base_model(r),
                                       places=6)
                no_seat = {**labor_env(r), "exists:var:te_pa_seat": False}
                self.assertAlmostEqual(ev("te_pa_p_labor_value", no_seat), labor_base_model(r), places=6)

    def test_a_strike_adds_its_points_before_the_band_and_the_factor(self):
        for r in self.READINGS:
            for pts in (4, 20, 30):
                with self.subTest(r=r, pts=pts):
                    want = clamp((r["unrest"] + r["law"] + 30 * r["je"] + r["harsh"] + pts) * r["staff"] * r["factor"],
                                 0, 100)
                    self.assertAlmostEqual(ev("te_pa_p_labor_value", labor_env(r, (1004, pts))), want, places=6)
        # the self-check's expectation is that same term, read from the points the strike staged on the organization
        # (not through the seat, the read under test: a seat that shows no mark must make the check BROKEN, not mute)
        r = dict(unrest=10, law=0, je=False, harsh=0, staff=1.25, factor=0.5)
        env = {**labor_env(r, (1004, 16)), "exists:scope:te_pa_orgv_mv": True,
               "in:scope:te_pa_orgv_mv": {"var:te_pa_orgv_pts": 16}}
        self.assertAlmostEqual(ev("te_pa_orgv_sc_expected", env), 16 * 1.25 * 0.5)
        blind = {**labor_env(r), "exists:scope:te_pa_orgv_mv": True, "in:scope:te_pa_orgv_mv": {"var:te_pa_orgv_pts": 16}}
        self.assertAlmostEqual(ev("te_pa_orgv_sc_expected", blind), 16 * 1.25 * 0.5)
        self.assertEqual(ev("te_pa_p_labor_org_strike", blind), 0)

    def test_the_formula_is_the_old_one_with_one_added_line(self):
        body = [ln.strip() for ln in block(GOALS_VALUES, "te_pa_p_labor_value").splitlines() if ln.strip()]
        self.assertEqual(body, [
            "value = te_pa_p_labor_unrest", "add = te_pa_p_labor_law",
            "if = { limit = { owner = { has_journal_entry = je_strike } } add = te_pa_p_labor_strike }",
            "add = te_pa_p_labor_harsh", "add = te_pa_p_labor_org_strike", "multiply = te_pa_p_labor_staff_factor",
            "multiply = te_pa_p_labor_factor", "min = 0", "max = te_pa_pressure_max"])


# ---------------------------------------------------------------------------
# The file's own house
# ---------------------------------------------------------------------------

class OwnTest(unittest.TestCase):
    def test_no_value_is_defined_twice(self):
        own = parse(ORGV_VALUES)
        for rel in VALUE_FILES[1:]:
            with self.subTest(file=rel):
                self.assertEqual(sorted(set(own) & set(parse(rel))), [])

    def test_nothing_names_a_kind_of_people(self):
        """The identity bar (§ 13.4 (b)): the Union's verbs, values and triggers read no culture, religion, homeland or
        acceptance (pa_identity_audit reads them under its verb rule; this is the plain-text check beside it)."""
        for rel in (ORGV_VALUES, ORGV_EFFECTS, ORGV_TRIGGERS):
            code = "\n".join(ln.split("#", 1)[0] for ln in text(rel).splitlines())
            with self.subTest(file=rel):
                self.assertNotRegex(code, r"\b(cu:|rel:|culture|religion|homeland|acceptance|is_pop_type)")

    def test_the_ledger_lines(self):
        cl = text("common/customizable_localization/te_pa_custom_loc.txt")
        loc = text("localization/english/te_miscellaneous_l_english.yml")
        fx = text(ORGV_EFFECTS)
        self.assertIn("te_pa_orgv_line = { OPEN = 400 SECRET = 401 }", fx)
        self.assertIn("te_pa_orgv_line = { OPEN = 402 SECRET = 403 }", fx)
        self.assertIn("te_pa_orgv_line = { OPEN = $LINE$ SECRET = $LINE$ }", fx)
        self.assertIn("te_pa_orgv_boycott_hit = { LINE = 404 }", fx)
        for n in range(400, 405):
            with self.subTest(code=n):
                self.assertIn(f"var:te_pa_l_verb ?= {n} }}\n\t\tlocalization_key = te_pa_ledger_verb_{n}", cl)
                self.assertRegex(loc, rf"(?m)^ te_pa_ledger_verb_{n}:0 \"")
        # a strike's line states its length in words (a ledger line may not read the player for a figure: the loc root
        # audit's public-panel rule), so the words follow te_pa_orgv_strike_months
        words = {6: "six"}[int(fig("te_pa_orgv_strike_months"))]
        for n in (402, 403):
            with self.subTest(strike_line=n):
                line = re.search(rf"(?m)^ te_pa_ledger_verb_{n}:0 \"(.*)\"$", loc).group(1)
                self.assertTrue(line.endswith(f"for {words} months"), line[-40:])


if __name__ == "__main__":
    unittest.main()
