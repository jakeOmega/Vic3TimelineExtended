"""Private Actors: Dominance's weight by the antitrust law (docs/systems/mod_systems/private_actors.md § Goals).

The owner, 2026-12-04: "could we also have Dominance's weight increased when cartels are legal and reduced when they
are illegal (with the latter in inverse proportion to their boldness), if that isn't already an effect?"

Pinned, by evaluating te_pa_w_dominance_value from the script (test_pa_org's evaluator, with the scripted triggers it
calls expanded from their own files and the owner's laws read in its country) against a model of the rule:

- where te_pa_cartel_lawful holds (Guilds and Chartered Monopolies, Freedom of Contract, Regulated Utilities outside
  infrastructure and power, Dirigiste Policy for a Favored firm, a monopoly charter), te_pa_w_dom_lawful is added;
- where a cartel is unlawful but no law bans it (Antitrust Enforcement, Regulated Utilities in its own sectors,
  Dirigiste Policy for a firm not Favored), te_pa_w_dom_unlawful times (1 - Boldness) / 2, held to 0-1, so the most
  cautious executive takes all of it and the boldest none;
- where a law bans cartels (private ownership ended, Command or Cooperative Economy), neither: Dominance's pressure is
  already 0 there, a charter and Freedom of Contract notwithstanding;
- the weight is still held to 0.5-1.5, and its worked figures (the PR's table) hold;
- the weight is read in the firm's scope at its turn, after the readings and the AI's posture the trigger reads;
- the Dominance concept says the antitrust law counts, and the weight moves both ways.

Run: .venv/bin/python -m pytest test_private_actors_dom_law.py -q
"""

import itertools
import re
import unittest
from pathlib import Path

from test_pa_org import Eval, items, parse, text

ROOT = Path(__file__).resolve().parent

GOAL_VALUES = "common/script_values/te_pa_goals_values.txt"
TRIGGER_FILES = ("common/scripted_triggers/te_pa_trust_triggers.txt", "common/scripted_triggers/te_pa_core_triggers.txt")
GOAL_EFFECTS = "common/scripted_effects/te_pa_goals_effects.txt"
CORE_EFFECTS = "common/scripted_effects/te_pa_core_effects.txt"
CONCEPTS = "localization/english/te_concepts_l_english.yml"

_CACHE: dict = {}


def values() -> dict:
    if "values" not in _CACHE:
        _CACHE["values"] = parse(GOAL_VALUES)
    return _CACHE["values"]


def triggers() -> dict:
    if "triggers" not in _CACHE:
        merged = {}
        for rel in TRIGGER_FILES:
            merged.update(parse(rel))
        _CACHE["triggers"] = merged
    return _CACHE["triggers"]


def fig(name: str) -> float:
    return float(values()[name][1])


class DomEval(Eval):
    """test_pa_org's evaluator, with a scripted trigger called `= yes` / `= no` evaluated from its own body, and
    `owner = { ... }` evaluated in the country, whose laws are env["laws"]."""

    def __init__(self, env: dict, country: dict | None = None):
        super().__init__(values(), env)
        self.country = country

    def holds(self, limit) -> bool:
        for key, op, v in items(limit):
            if key == "owner" and isinstance(v, (dict, list)):
                ok = DomEval(self.country, None).holds(v)
            elif key == "has_law":
                ok = v.removeprefix("law_type:") in self.env["laws"]
            elif key in triggers() and v in ("yes", "no"):
                ok = self.holds(triggers()[key][1]) == (v == "yes")
            else:
                ok = super().holds({key: (op, v)})
            if not ok:
                return False
        return True


ANTITRUST = ("law_guilds_chartered_monopolies", "law_freedom_of_contract", "law_trust_busting",
             "law_regulated_utilities", "law_dirigisme", "law_command_cooperative_economy")
ECONOMY = ("law_laissez_faire", "law_command_economy", "law_cooperative_ownership")


def regime(antitrust: str, economy: str, utility: bool, favored: bool, charter: bool) -> str:
    """The rule as § The Trust states it: banned, lawful or unlawful."""
    if economy in ("law_command_economy", "law_cooperative_ownership") or antitrust == "law_command_cooperative_economy":
        return "banned"
    if charter or antitrust in ("law_guilds_chartered_monopolies", "law_freedom_of_contract"):
        return "lawful"
    if antitrust == "law_regulated_utilities":
        return "unlawful" if utility else "lawful"
    if antitrust == "law_dirigisme":
        return "lawful" if favored else "unlawful"
    return "unlawful"


def model(bold: float, cond: int, cycle: int, reg: str) -> float:
    w = 1 + 0.15 * (cond == 1) + 0.3 * bold + 0.2 * (cycle == 1) - 0.2 * (cycle == -1)
    if reg == "lawful":
        w += 0.2
    elif reg == "unlawful":
        w += -0.3 * min(1.0, max(0.0, (1 - bold) / 2))
    return min(1.5, max(0.5, w))


def weight(bold: float, cond: int = 0, cycle: int = 0, antitrust: str = "law_trust_busting",
           economy: str = "law_laissez_faire", utility: bool = False, favored: bool = False,
           charter: bool = False) -> float:
    env = {"te_pa_v_bold": bold, "var:te_pa_cond": cond, "var:te_pa_cycle": cycle,
           "var:te_pa_posture": 1 if favored else 0}
    if utility:
        env["var:te_pa_g_f_power"] = 1
    if charter:
        env["var:te_pa_charter"] = 1
    country = {"laws": {antitrust, economy}}
    return DomEval(env, country).num("te_pa_w_dominance_value")


class LawTermTest(unittest.TestCase):
    def test_the_named_first_guesses(self):
        self.assertEqual(fig("te_pa_w_dom_lawful"), 0.2)
        self.assertEqual(fig("te_pa_w_dom_unlawful"), -0.3)
        # asymmetric on purpose (the owner's standing preference: never a mirrored pair)
        self.assertNotEqual(fig("te_pa_w_dom_lawful"), -fig("te_pa_w_dom_unlawful"))
        src = text(GOAL_VALUES)
        head = src[:src.index("te_pa_w_dom_lawful = ")]
        self.assertIn("first guess", head[-900:])
        self.assertIn("in inverse proportion to their boldness", head[-900:])

    def test_the_timidity_factor_is_held_to_0_1_and_falls_with_boldness(self):
        ops = list(items(values()["te_pa_w_dom_timid_value"][1]))
        self.assertEqual([(k, v) for k, _o, v in ops[-2:]], [("min", "0"), ("max", "1")])
        for bold, want in ((-1, 1.0), (-0.5, 0.75), (0, 0.5), (0.5, 0.25), (1, 0.0)):
            with self.subTest(bold=bold):
                got = DomEval({"te_pa_v_bold": bold}).num("te_pa_w_dom_timid_value")
                self.assertAlmostEqual(got, want, places=6)
        # Boldness's own range is -1 to 1, so the factor spans its whole 0-1
        bold = list(items(values()["te_pa_v_bold"][1]))
        self.assertEqual([(k, v) for k, _o, v in bold[-2:]], [("min", "-1"), ("max", "1")])

    def test_the_weight_across_laws_and_readings(self):
        for antitrust, economy, utility, favored, charter in itertools.product(
                ANTITRUST, ECONOMY, (False, True), (False, True), (False, True)):
            reg = regime(antitrust, economy, utility, favored, charter)
            for bold, cond, cycle in itertools.product((-1, -0.5, 0, 0.5, 1), (-1, 0, 1), (-1, 0, 1)):
                with self.subTest(antitrust=antitrust, economy=economy, utility=utility, favored=favored,
                                  charter=charter, bold=bold, cond=cond, cycle=cycle):
                    got = weight(bold, cond, cycle, antitrust, economy, utility, favored, charter)
                    self.assertAlmostEqual(got, model(bold, cond, cycle, reg), places=6)

    def test_the_worked_figures(self):
        # The PR's table: a firm neither prosperous nor failing, in neither a boom nor a slump.
        before = {-1: 0.7, 0: 1.0, 1: 1.3}
        lawful = {-1: 0.9, 0: 1.2, 1: 1.5}
        unlawful = {-1: 0.5, 0: 0.85, 1: 1.3}
        for bold in (-1, 0, 1):
            with self.subTest(bold=bold):
                self.assertAlmostEqual(weight(bold, antitrust="law_freedom_of_contract"), lawful[bold], places=6)
                self.assertAlmostEqual(weight(bold, antitrust="law_trust_busting"), unlawful[bold], places=6)
                self.assertAlmostEqual(weight(bold, antitrust="law_command_cooperative_economy"), before[bold],
                                       places=6)
        # the most cautious executive under Antitrust Enforcement reads 0.4 before the clamp: the clamp binds
        self.assertAlmostEqual(weight(-1, antitrust="law_trust_busting"), 0.5, places=6)
        # a bold executive is not put off at all
        self.assertAlmostEqual(weight(1, antitrust="law_trust_busting"),
                               weight(1, antitrust="law_command_cooperative_economy"), places=6)

    def test_a_ban_adds_neither_term(self):
        # Freedom of Contract or a charter under an economy that has ended private ownership: banned, no +0.2
        for economy in ("law_command_economy", "law_cooperative_ownership"):
            for antitrust, charter in (("law_freedom_of_contract", False), ("law_trust_busting", True)):
                with self.subTest(economy=economy, antitrust=antitrust, charter=charter):
                    self.assertAlmostEqual(weight(0, antitrust=antitrust, economy=economy, charter=charter), 1.0,
                                           places=6)
        self.assertAlmostEqual(weight(-1, antitrust="law_command_cooperative_economy", charter=True), 0.7, places=6)

    def test_the_posture_arm_counts(self):
        # The decision (pr_body.md): the weight reads te_pa_cartel_lawful whole, so Favoring a firm under Dirigiste
        # Policy makes its cartel lawful for the weight too, as it does for its status on the card.
        self.assertAlmostEqual(weight(0, antitrust="law_dirigisme", favored=True), 1.2, places=6)
        self.assertAlmostEqual(weight(0, antitrust="law_dirigisme", favored=False), 0.85, places=6)
        body = re.sub(r"\s+", " ", text(GOAL_VALUES)[text(GOAL_VALUES).index("te_pa_w_dominance_value = {"):])
        self.assertIn("if = { limit = { te_pa_cartel_lawful = yes } add = te_pa_w_dom_lawful }", body)
        self.assertIn("else_if = { limit = { te_pa_cartel_banned = no } add = { value = te_pa_w_dom_unlawful "
                      "multiply = te_pa_w_dom_timid_value } }", body)


class ScopeTest(unittest.TestCase):
    def test_the_weight_is_read_only_at_the_firms_turn(self):
        # te_pa_w_<g>_value is set once, by te_pa_score_one, in the firm's own scope; nothing else reads the Dominance
        # weight's value (a GUI or loc read from another scope would read te_pa_cartel_lawful's owner wrongly).
        for path in [*ROOT.joinpath("common").rglob("*.txt"), *ROOT.joinpath("gui").rglob("*.gui"),
                     *ROOT.joinpath("localization", "english").rglob("*.yml")]:
            src = path.read_text(encoding="utf-8-sig")
            rel = path.relative_to(ROOT).as_posix()
            with self.subTest(file=rel):
                if rel == GOAL_VALUES:
                    self.assertEqual(src.count("te_pa_w_dominance_value"), 1)
                else:
                    self.assertNotIn("te_pa_w_dominance_value", src)
        score_one = re.sub(r"\s+", " ", text(GOAL_EFFECTS))
        self.assertIn("set_variable = { name = te_pa_w_$G$ value = te_pa_w_$G$_value }", score_one)

    def test_what_the_trigger_reads_is_written_earlier_in_the_turn(self):
        core = text(CORE_EFFECTS)
        turn = core[core.index("te_pa_turn = {"):]
        turn = turn[:turn.index("\n}\n")]
        at = turn.index("te_pa_score_goals = yes")
        # the sector features (te_pa_cartel_utility) and the AI's posture come before the scores
        self.assertLess(turn.index("te_pa_gen_assess = yes"), at)
        self.assertLess(turn.index("te_pa_ai_posture = yes"), at)
        # the trigger chain reads only the firm, its owner and their variables: no saved scope, no ROOT
        for name in ("te_pa_cartel_lawful", "te_pa_cartel_banned", "te_pa_cartel_utility"):
            with self.subTest(trigger=name):
                body = str(triggers()[name][1])
                self.assertNotIn("scope:", body)
                self.assertNotIn("root", body.lower())


class ConceptTest(unittest.TestCase):
    def test_the_concept_says_what_the_code_does(self):
        line = next(ln for ln in text(CONCEPTS).splitlines() if ln.startswith(" concept_te_pa_goal_dominance_desc:"))
        # The goal concepts are held to 500 rendered characters (test_private_actors_window.GoalConceptTest), which left
        # this one room for a sentence: the law's direction and the executive's part are the guide's (03-economy.md's
        # goal table) and the system doc's.
        self.assertTrue(line.rstrip().endswith('The antitrust law sways it too."'), line)
        self.assertGreater(fig("te_pa_w_dom_lawful"), 0)
        self.assertLess(fig("te_pa_w_dom_unlawful"), 0)
        cautious = DomEval({"te_pa_v_bold": -1}).num("te_pa_w_dom_timid_value")
        bold = DomEval({"te_pa_v_bold": 1}).num("te_pa_w_dom_timid_value")
        self.assertGreater(cautious, bold)
        self.assertEqual(bold, 0)


if __name__ == "__main__":
    unittest.main()
