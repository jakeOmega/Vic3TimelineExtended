"""Private Actors organizations, slice B1: the Vanguard or paramilitary's arithmetic and its verbs' fixed forms
(docs/superpowers/specs/2026-12-01-pa-organizations-design.md § 10.3, § 10.9, § 10.10, § 21.8, § 21.18).

Each value is evaluated from the script (te_pa_orgv_b_values.txt and the values it reads, by test_pa_osa's evaluator)
and held to a Python model written from the design's own figures, so a builder who moves a term, a bound or a branch
hears of it here. Pinned:

- the head of state's or the heir's chance (§ 10.10): 30 times the wing's reach, every police, internal security and
  privacy law, Home Affairs' level and Emergency Measures, held at 0 and rounded; every law it names exists;
- Street Fight's step (§ 21.8): 10 times the fighter's reach, the open body's or the network's, the wing's at Armed;
  the foe's outrage +10 held to A1a's 30;
- Expropriate (§ 10.3): twice a year's dues, held to the room under the Funds' cap, never below 0;
- the regicide's Standing and wing (§ 10.10), held to their bounds;
- the AI's answer to a March (§ 10.9): its three weights by the group in government and the posture;
- the fixed forms the engine needs: the attempt's random_list weights are literals (5, 5, 90), each mark's writer is a
  ladder of literal multipliers for a year (te_pa_orgv_mark_<m>), the kill drops every stored reference to the
  victim before kill_character, the self-check can fail, and an AI government's answer to an attempt takes each
  action behind its own test.

Run: .venv/bin/python -m pytest test_pa_orgv_b.py -q
"""

import itertools
import re
import unittest
from pathlib import Path

from test_pa_org import block, parse
from test_pa_osa import OsaEval, law_names, paradox_round

ROOT = Path(__file__).resolve().parent

B_EFFECTS = "common/scripted_effects/te_pa_orgv_b_effects.txt"
B_VALUES = "common/script_values/te_pa_orgv_b_values.txt"
B_TRIGGERS = "common/scripted_triggers/te_pa_orgv_b_triggers.txt"


def text(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8-sig")


# ---------------------------------------------------------------------------
# The head of state or the heir (§ 10.10)
# ---------------------------------------------------------------------------

# The design's figures, law by law (§ 10.10, "Its chance").
POLICE = {"law_no_police": 5, "law_local_police": 0, "law_private_policing": 0, "law_dedicated_police": -10,
          "law_militarized_police": -20}
INTERNAL = {"secret": -20, "law_national_guard": -5, "law_no_home_affairs": 0, "law_guaranteed_liberties": 0}
PRIVACY = {"law_intrusive_surveillance": -15, "law_minimal_privacy_protection": -8, None: 0}


def regicide_model(reach, police, internal, privacy, ha=0, em=False) -> float:
    out = 30 * reach + POLICE[police] - 5 * ha + INTERNAL[internal] + PRIVACY[privacy] - 10 * em
    return paradox_round(max(0, out))


def regicide_script(reach, police, internal, privacy, ha=0, em=False) -> float:
    laws = {police} | ({internal} if internal != "secret" else set()) | ({privacy} if privacy else set())
    env = {"te_pa_org_reach_arm": reach, "te_pa_org_home_affairs_level": ha,
           "te_pa_orgv_secret_police": internal == "secret", "te_pa_osa_em_in_force": em}
    return OsaEval(env, laws).value("te_pa_org_regicide_chance")


class RegicideChanceTest(unittest.TestCase):
    def test_every_law_it_names_exists(self):
        named = set(re.findall(r"law_type:(\w+)", text(B_VALUES)))
        self.assertGreaterEqual(len(named), 6)
        self.assertEqual(sorted(named - law_names()), [])

    def test_the_chance_under_each_law(self):
        for police, internal, privacy, reach, ha, em in itertools.product(
                POLICE, INTERNAL, PRIVACY, (0.2, 1.0, 1.5), (0, 3), (False, True)):
            with self.subTest(police=police, internal=internal, privacy=privacy, reach=reach, ha=ha, em=em):
                got = regicide_script(reach, police, internal, privacy, ha, em)
                self.assertEqual(got, regicide_model(reach, police, internal, privacy, ha, em))
                self.assertGreaterEqual(got, 0)

    def test_a_strong_police_state_reads_zero(self):
        # § 10.10: "suppressed strongly by police and intelligence laws" (the owner): a strong wing under Militarized
        # Police, a secret police law and Intrusive Surveillance has no chance at all, so no attempt aims at the ruler
        self.assertEqual(regicide_script(1.5, "law_militarized_police", "secret", "law_intrusive_surveillance"), 0)
        self.assertGreater(regicide_script(1.0, "law_no_police", "law_no_home_affairs", None), 30)

    def test_the_gate_reads_the_chance(self):
        gate = block("common/scripted_triggers/te_pa_orgv_b_triggers.txt", "te_pa_orgv_regicide_open")
        self.assertIn("te_pa_gen_org_regicide = yes", gate)
        self.assertIn("te_pa_org_regicide_chance > 0", gate)


# ---------------------------------------------------------------------------
# Street Fight and Expropriate (§ 10.3, § 21.8)
# ---------------------------------------------------------------------------


class StreetFightTest(unittest.TestCase):
    def test_the_step_is_ten_times_the_fighters_reach(self):
        for reach, arm, armed in itertools.product((0.2, 0.8, 1.5), (0.4, 1.2), (False, True)):
            with self.subTest(reach=reach, arm=arm, armed=armed):
                env = {"te_pa_orgv_reach_now": reach, "te_pa_org_reach_arm": arm, "te_pa_osa_armed": armed}
                got = OsaEval(env).value("te_pa_orgv_fight_step_value")
                self.assertAlmostEqual(got, 10 * (arm if armed else reach))

    def test_the_foes_outrage(self):
        for outrage in (0, 15, 25, 30):
            with self.subTest(outrage=outrage):
                got = OsaEval({"te_pa_ml_outrage_value": outrage}).value("te_pa_orgv_outrage_after_fight")
                self.assertEqual(got, min(30, outrage + 10))


class ExpropriateTest(unittest.TestCase):
    def test_twice_a_years_dues_held_to_the_room(self):
        for year, room in ((1000, 5000), (1000, 1500), (1000, 0), (0, 5000), (1000, -200)):
            with self.subTest(year=year, room=room):
                got = OsaEval({"te_pa_funds_year": year, "te_pa_funds_room": room}).value("te_pa_orgv_expr_value")
                self.assertEqual(got, max(0, min(2 * year, room)))


# ---------------------------------------------------------------------------
# The regicide's marks on the organization (§ 10.10)
# ---------------------------------------------------------------------------


class RegicideMarksTest(unittest.TestCase):
    def test_standing_and_the_wing(self):
        for stand, arm in ((100, 50), (40, 5), (10, 0)):
            with self.subTest(stand=stand, arm=arm):
                ev = OsaEval({"te_pa_v_stand": stand, "te_pa_v_arm": arm})
                self.assertEqual(ev.value("te_pa_org_stand_after_regicide"), max(0, stand - 30))
                self.assertEqual(ev.value("te_pa_org_stand_after_regicide_failed"), max(0, stand - 15))
                self.assertEqual(ev.value("te_pa_org_arm_after_regicide_failed"), max(0, arm - 10))

    def test_the_revulsion_and_the_anger_run_their_months(self):
        ev = OsaEval({"te_history_month_index": 1000})
        self.assertEqual(ev.value("te_pa_org_revulsion_end"), 1024)
        self.assertEqual(ev.value("te_pa_org_anger_end"), 1012)


# ---------------------------------------------------------------------------
# The March (§ 10.9)
# ---------------------------------------------------------------------------


def march_model(gov: bool, posture: int) -> tuple:
    let = 1 + 4 * gov + 4 * (posture == 1)
    police = 3
    forbid = 0 if gov else 1 + 4 * (posture == -1)
    return let, police, forbid


class MarchTest(unittest.TestCase):
    def test_the_ais_weights(self):
        for gov, posture in itertools.product((False, True), (-1, 0, 1)):
            with self.subTest(gov=gov, posture=posture):
                env = {}
                if gov:
                    env["var:te_pa_ig_gov"] = 1
                env["var:te_pa_posture"] = posture
                ev = OsaEval(env)
                got = tuple(ev.value(f"te_pa_org_march_ai_{n}") for n in ("let", "police", "forbid"))
                self.assertEqual(got, march_model(gov, posture))

    def test_once_in_six_years_an_organization(self):
        self.assertEqual(OsaEval({"te_history_month_index": 1000}).value("te_pa_orgv_march_since"), 928)

    def test_once_in_10_to_30_years_a_country(self):
        # the owner's 2026-12-11 ask: a country's March once in 10 to 30 years, whichever organization marches
        may = block(B_TRIGGERS, "te_pa_orgv_may_march")
        self.assertIn("owner = { te_pa_orgv_v_march_cn_next <= te_history_month_index }", may)
        turn = block(B_EFFECTS, "te_pa_orgv_march_turn")
        self.assertIn("set_variable = { name = te_pa_org_march_cn_next value = te_history_month_index }", turn)
        gaps = [int(n) for n in re.findall(r"name = te_pa_org_march_cn_next add = (\d+)", turn)]
        self.assertEqual(gaps, [120, 180, 240, 300, 360])
        self.assertEqual(OsaEval({}).value("te_pa_orgv_v_march_cn_next"), -1000)

    def test_the_answers_weigh_more(self):
        # the same ask: rarer, so each answer counts for more
        ev = OsaEval({})
        got = {n: ev.value(n) for n in ("te_pa_org_march_months", "te_pa_org_march_outrage", "te_pa_org_march_griev",
                                        "te_pa_org_march_fv", "te_pa_org_march_repress")}
        self.assertEqual(got, {"te_pa_org_march_months": 24, "te_pa_org_march_outrage": 10,
                               "te_pa_org_march_griev": 2, "te_pa_org_march_fv": 10, "te_pa_org_march_repress": 10})
        self.assertIn("days = 365", block(B_EFFECTS, "te_pa_org_march_police"))
        self.assertIn("days = 730", block(B_EFFECTS, "te_pa_org_march_forbid"))

    def test_the_ai_draws_by_the_weights(self):
        turn = block(B_EFFECTS, "te_pa_orgv_march_turn")
        for n in ("let", "police", "forbid"):
            self.assertIn(f"te_pa_org_march_ai_{n}", turn)
            self.assertIn(f"te_pa_org_march_{n}", turn)


# ---------------------------------------------------------------------------
# The fixed forms the engine needs
# ---------------------------------------------------------------------------


class FormTest(unittest.TestCase):
    def test_the_attempts_weights_are_literals(self):
        # random_list takes no script value for a weight: 5% the head of state, 5% the heir, 90% a leader
        attempt = block(B_EFFECTS, "te_pa_orgv_assn_leader_attempt")
        rl = attempt[attempt.index("random_list"):]
        self.assertEqual(re.findall(r"^\t\t\t(\d+) = \{", rl, re.M)[:3], ["5", "5", "90"])

    def test_each_mark_is_a_ladder_of_literals_for_a_year(self):
        for m in ("attacked", "sabotaged_infra"):
            with self.subTest(mark=m):
                body = block(B_EFFECTS, f"te_pa_orgv_mark_{m}")
                self.assertLess(body.index(f"remove_modifier_if_exists_effect = {{ MODIFIER = te_pa_org_{m} }}"),
                                body.index("add_modifier"))
                adds = re.findall(rf"add_modifier = \{{ name = te_pa_org_{m} days = 365 multiplier = ([\d.]+) \}}",
                                  body)
                self.assertEqual(adds, ["1.5", "1.25", "1", "0.75", "0.5", "0.25"])
                lines = [float(x) for x in re.findall(r"local_var:te_pa_orgv_sm >= ([\d.]+)", body)]
                # each step's line halfway between its multiplier and the next one down
                self.assertEqual(lines, [1.375, 1.125, 0.875, 0.625, 0.375])

    def test_the_kill_drops_every_reference_first(self):
        kill = block(B_EFFECTS, "te_pa_orgv_kill")
        last_drop = kill.rindex("remove_variable = te_pa_exec")
        self.assertIn("every_political_movement", kill)
        self.assertIn("every_company", kill)
        self.assertLess(last_drop, kill.index("kill_character = { hidden = yes }"))

    def test_the_self_check_can_fail(self):
        read = block("common/scripted_effects/te_pa_org_effects.txt", "te_pa_org_monthly")
        self.assertIn("TE_SELF_CHECK OK org_regicide_succession", read)
        self.assertIn("TE_SELF_CHECK BROKEN org_regicide_succession", read)
        self.assertIn("te_pa_orgv_victim", read)

    def test_an_ai_governments_answer_takes_each_action_behind_its_test(self):
        ai = block(B_EFFECTS, "te_pa_org_regicide_answer")
        for test, act in (("te_pa_osa_can_prosecute", "te_pa_osa_prosecute = yes"),
                          ("te_pa_osa_can_ban", "te_pa_osa_ban = yes"),
                          ("te_pa_osa_can_sweep", "te_pa_osa_sweep = yes"),
                          ("te_pa_osa_can_em_set", "te_pa_osa_em_on = yes")):
            with self.subTest(action=act):
                self.assertLess(ai.index(test), ai.index(act))

    def test_every_value_is_defined_once(self):
        # a second top-level definition of a name is dropped by the engine without a word
        names = re.findall(r"^(\w+) = ", text(B_VALUES), re.M)
        self.assertIn("te_pa_org_regicide_chance", names)
        self.assertEqual(sorted(n for n in set(names) if names.count(n) > 1), [])
        self.assertIn("te_pa_org_regicide_chance", parse(B_VALUES))


if __name__ == "__main__":
    unittest.main()
