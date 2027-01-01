"""The AI's rare decision to strike first (nuclear_first_use_values.txt, nd_ai_weigh_first_use)."""

import itertools
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "scripts/analysis"))

import nuclear_first_use_odds as odds  # noqa: E402
from nuclear_incident_rates import RiskModel, parse_script  # noqa: E402

EFFECTS = {k: v for k, _, v in parse_script(ROOT / "common/scripted_effects/nuclear_deterrence_effects.txt")}
TRIGGERS = {k: v for k, _, v in parse_script(ROOT / "common/scripted_triggers/nuclear_deterrence_triggers.txt")}
VALUES = {k: v for k, _, v in parse_script(odds.FIRST_USE)}


def walk(clauses, path=()):
    for key, _, value in clauses:
        yield path, key, value
        if isinstance(value, list):
            yield from walk(value, path + (key,))


class Script(RiskModel):
    """The shipped values, evaluated for a Case: the model must give the same."""

    def __init__(self, case):  # the parent's constructor parses files this doesn't need
        self.case = case
        self.values = VALUES
        self.triggers = {}
        stakes = ("last_resort", "survival", "core", "losing", "defied", "ordinary")
        rank = stakes.index(case.stake)
        self.answers = {
            "nd_ai_last_resort_against": rank == 0, "nd_enemy_threatens_existence": rank <= 1,
            "nd_core_threatened_by": rank <= 2, "nd_is_losing_war_to": rank in (0, 2, 3),
            "nd_was_defied_by": rank <= 4, "nd_has_armed_guarantor_against": case.guarantor,
            "nd_has_armed_friend_against": case.guarantor or case.friend,
            "nd_ai_answer_restrains": case.answerable, "nd_ai_could_disarm": False,
            "is_revolutionary": case.insurgency, "is_secessionist": False,
            "nd_regime_is_restraint": case.restraint, "nd_crisis_stage_at_least": case.acute,
            "var:nd_crisis_opponent": True,
        }

    def condition(self, clauses, p, crisis=False):
        for key, _, value in clauses:
            if key == "scope:nd_sv_enemy":
                answer = self.condition(value, "enemy")
            elif key == "OR":
                answer = any(self.condition([c], p) for c in value)
            elif key == "NOT":
                answer = not self.condition(value, p)
            elif key == "has_variable":
                answer = self.case.npt_theirs if p == "enemy" else self.case.npt_ours
            elif key == "nd_believed_armed":
                answer = value == "no"
            elif key.startswith("ruler_is_"):
                answer = key == f"ruler_is_{self.case.ruler}"
            else:
                answer = self.answers[key]
            if not answer:
                return False
        return True

    def number(self, value, p):
        if value == "nd_taboo_ai_use_factor":
            return odds.FirstUseModel().taboo_factor(self.case.taboo)
        if value == "nd_taboo_ai_last_resort_factor":
            return 0.1
        if value == "nd_ai_fu_rival_warheads":
            return self.case.rival_warheads
        return super().number(value, p)


class TestOdds(unittest.TestCase):
    def test_the_model_matches_the_script(self):
        model = odds.FirstUseModel()
        cases = [odds.Case(stake, taboo, guarantor, friend, ours, theirs, rivals, answerable, ruler=ruler, acute=acute)
                 for stake, taboo, guarantor, friend, ours, theirs, rivals, answerable, ruler, acute in itertools.product(
                     ("last_resort", "survival", "core", "losing", "defied", "ordinary"), (35, 60), (True, False),
                     (True, False), (True, False), (True, False), (0, 200), (True, False),
                     ("aggressive", "cautious"), (True, False))]
        cases += [odds.Case("losing", insurgency=True), odds.Case("losing", restraint=True)]
        for case in cases:
            script = Script(case)
            for value, answer in (("nd_ai_fu_month", model.month(case)), ("nd_ai_fu_deadline", model.deadline(case))):
                self.assertAlmostEqual(script.number(value, None), answer * odds.UNIT, delta=1.5, msg=f"{value} {case}")

    def test_each_restraint_lowers_the_chance(self):
        model = odds.FirstUseModel()
        free = model.month(odds.Case("losing"))
        for held in (dict(guarantor=True), dict(friend=True), dict(npt_ours=True), dict(npt_theirs=True),
                     dict(rival_warheads=20), dict(taboo=65), dict(answerable=True), dict(insurgency=True)):
            self.assertLess(model.month(odds.Case("losing", **held)), free, held)

    def test_the_world_is_near_one_percent_a_year(self):
        """Owner, 2026-12-31: about 1%; 10% is too high and 0.1% may be too low."""
        self.assertTrue(0.005 < sum(odds.yearly("central")) < 0.015)
        self.assertGreater(sum(odds.yearly("low")), 0.001)
        self.assertLess(sum(odds.yearly("high")), 0.04)
        self.assertGreater(odds.yearly("central")[0], 0.001, "deliberate use must not vanish")

    def test_the_bomber_age_is_no_likelier_to_misfire(self):
        risk = RiskModel()
        for world in odds.WORLDS.values():
            self.assertLess(odds.unordered(risk, world, bombers=True), odds.unordered(risk, world))
        self.assertGreater(odds.war_year(risk, bombers=True), 0.015, "turned down, not off")


class TestScript(unittest.TestCase):
    def test_the_rolls_come_to_the_chance(self):
        """Each branch's nested rolls multiply out to var:nd_ai_fu_chance in 100,000, with no roll past 100."""
        clauses = EFFECTS["nd_ai_weigh_first_use"]
        inner = next(v for k, _, v in clauses if k == "if")
        divisor = {"nd_ai_fu_roll_finest": 1, "nd_ai_fu_roll_fine": 10, "nd_ai_fu_roll_whole": 100,
                   "nd_ai_fu_roll_coarse": 1000}
        for name, by in divisor.items():
            fields = {k: v for k, _, v in VALUES[name]}
            self.assertEqual(float(fields.get("divide", 1)), by)
            self.assertEqual(fields["value"], "var:nd_ai_fu_chance")
        limits = []
        for branch in [v for k, _, v in inner if k in ("if", "else_if", "else")]:
            rolls = [v for _, k, v in walk(branch) if k == "chance"]
            if not rolls:
                continue  # the log of a decision
            top = next((float(v) for _, k, v in walk(branch) if k == "var:nd_ai_fu_chance"), 50000)
            product = 1.0
            for roll in rolls[:-1]:
                product *= int(roll) / 100
            self.assertAlmostEqual(product / 100 / divisor[rolls[-1]], 1 / odds.UNIT)
            self.assertLessEqual(top / divisor[rolls[-1]], 100)
            limits.append(top)
        self.assertEqual(limits, [100, 1000, 10000, 50000])
        self.assertEqual(odds.load_first_use()["nd_ai_fu_deadline_max"], 50000)

    def test_only_an_ai_is_rolled_and_only_for_a_first_use(self):
        inner = next(v for k, _, v in EFFECTS["nd_ai_weigh_first_use"] if k == "if")
        limit = next(v for k, _, v in inner if k == "limit")
        self.assertIn(("is_ai", "=", "yes"), limit)
        keys = [k for k, _, _ in limit]
        for gate in ("nd_doctrine_permits_strike", "nd_ai_first_use_open", "has_war_with", "nd_reaches_country"):
            self.assertIn(gate, keys)
        self.assertIn(("NOT", "=", [("nd_was_struck_by", "=", [("ENEMY", "=", "$ENEMY$")])]), limit)

    def test_retaliation_needs_no_decision(self):
        judged = [v for k, _, v in TRIGGERS["nd_ai_nuclear_use_justified"] if k == "OR"][-1]
        self.assertEqual([k for k, _, _ in judged], ["nd_was_struck_by", "AND"])
        self.assertEqual([k for k, _, _ in judged[1][2]],
                         ["has_variable", "var:nd_ai_first_use_on", "nd_ai_first_use_open"])

    def test_the_order_passes_every_gate_of_a_strike(self):
        order = [(k, v) for _, k, v in walk(EFFECTS["nd_ai_first_use_monthly"])]
        for gate in ("nd_doctrine_permits_strike", "nd_pledge_permits_strike", "nd_ai_nuclear_use_justified"):
            self.assertIn(gate, [k for k, _ in order])
        for gate in ("nd_war_law_permits_strategic_strike", "nd_forces_assembled", "nd_command_intact"):
            self.assertIn((gate, "yes"), order)
        text = (ROOT / "common/scripted_effects/nuclear_deterrence_effects.txt").read_text(encoding="utf-8-sig")
        self.assertEqual(len(re.findall(r"\tnd_ai_first_use_monthly = yes", text)), 1)


if __name__ == "__main__":
    unittest.main()
