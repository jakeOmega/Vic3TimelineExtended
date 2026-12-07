"""Private Actors: Dominance's weight by the antitrust law (docs/systems/mod_systems/private_actors.md § Goals).

The owner, 2026-12-04: "could we also have Dominance's weight increased when cartels are legal and reduced when they
are illegal (with the latter in inverse proportion to their boldness), if that isn't already an effect?" Asked which
Boldness, the temperament or the 0-100 figure on the firm's page, the owner, the same day: "I meant this [the firm page
figure], but the current form is defensible. I'd lean towards the firm page one".

Pinned, by evaluating te_pa_w_dominance_value from the script (test_pa_org's evaluator, with the scripted triggers it
calls expanded from their own files and the owner's laws read in its country) against a model of the rule:

- where te_pa_cartel_lawful holds (Guilds and Chartered Monopolies, Freedom of Contract, Regulated Utilities outside
  infrastructure and power, Dirigiste Policy for a National Champion (the privileges spec § 4.5), a monopoly
  charter), te_pa_w_dom_lawful is added;
- where a cartel is unlawful but no law bans it (Antitrust Enforcement, Regulated Utilities in its own sectors,
  Dirigiste Policy for a firm not a champion), te_pa_w_dom_unlawful times 1 - Boldness / 100, held to 0-1, Boldness being
  the firm page's 0-100 figure (te_pa_ladder_bold_value), never the temperament (te_pa_v_bold): a firm at Boldness 0
  takes all of it, one at 100 none;
- that Boldness is evaluated at the turn, from the turn's own readings, not read from the row or the stored total;
- where a law bans cartels (private ownership ended, Command or Cooperative Economy), neither: Dominance's pressure is
  already 0 there, a charter and Freedom of Contract notwithstanding;
- the weight is still held to 0.5-1.5, and its worked figures (the PR's table) hold;
- Market Power and Grievance raise that Boldness, so they soften the law's deterrent, never past the old weight;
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
PROTECT_VALUES = "common/script_values/te_pa_protect_values.txt"
TRIGGER_FILES = ("common/scripted_triggers/te_pa_trust_triggers.txt", "common/scripted_triggers/te_pa_core_triggers.txt")
GOAL_EFFECTS = "common/scripted_effects/te_pa_goals_effects.txt"
CORE_EFFECTS = "common/scripted_effects/te_pa_core_effects.txt"
PROTECT_EFFECTS = "common/scripted_effects/te_pa_protect_effects.txt"
CONCEPTS = "localization/english/te_concepts_l_english.yml"

_CACHE: dict = {}


def values() -> dict:
    """The goals' values, with Boldness's (te_pa_protect_values.txt) beside them."""
    if "values" not in _CACHE:
        merged = dict(parse(PROTECT_VALUES))
        merged.update(parse(GOAL_VALUES))
        # the privileges spec (§ 5.2): Boldness's Entrenchment and Favor terms
        merged.update(parse("common/script_values/te_pa_pv_values.txt"))
        _CACHE["values"] = merged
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


def body_of(name: str) -> str:
    src = text(GOAL_VALUES)
    start = src.index(f"\n{name} = {{") + 1
    return re.sub(r"\s+", " ", src[start:src.index("\n}\n", start)])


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
# Temperament (te_pa_v_bold, -1 to 1) paired with the page's Boldness (0-100) against the grain, so a factor that read
# the temperament, or read the page's Boldness the wrong way up, misses.
BOLD_PAIRS = ((-1, 70), (-0.5, 100), (0, 0), (0.5, 40), (1, 15))


def regime(antitrust: str, economy: str, utility: bool, champ: bool, charter: bool) -> str:
    """The rule as § The Trust states it: banned, lawful or unlawful."""
    if economy in ("law_command_economy", "law_cooperative_ownership") or antitrust == "law_command_cooperative_economy":
        return "banned"
    if charter or antitrust in ("law_guilds_chartered_monopolies", "law_freedom_of_contract"):
        return "lawful"
    if antitrust == "law_regulated_utilities":
        return "unlawful" if utility else "lawful"
    if antitrust == "law_dirigisme":
        return "lawful" if champ else "unlawful"
    return "unlawful"


def model(bold: float, page_bold: float, cond: int, cycle: int, reg: str) -> float:
    w = 1 + 0.15 * (cond == 1) + 0.3 * bold + 0.2 * (cycle == 1) - 0.2 * (cycle == -1)
    if reg == "lawful":
        w += 0.2
    elif reg == "unlawful":
        w += -0.3 * min(1.0, max(0.0, 1 - page_bold / 100))
    return min(1.5, max(0.5, w))


def weight(bold: float, page_bold: float = 40, cond: int = 0, cycle: int = 0, antitrust: str = "law_trust_busting",
           economy: str = "law_laissez_faire", utility: bool = False, champ: bool = False,
           charter: bool = False) -> float:
    env = {"te_pa_v_bold": bold, "te_pa_ladder_bold_value": page_bold, "var:te_pa_cond": cond,
           "var:te_pa_cycle": cycle}
    if champ:
        env["var:te_pa_pv_champ"] = 1000
    if utility:
        env["var:te_pa_g_f_power"] = 1
    if charter:
        env["var:te_pa_charter"] = 1
    country = {"laws": {antitrust, economy}}
    return DomEval(env, country).num("te_pa_w_dominance_value")


def timid(page_bold: float, bold: float = 0) -> float:
    return DomEval({"te_pa_ladder_bold_value": page_bold, "te_pa_v_bold": bold}).num("te_pa_w_dom_timid_value")


class LawTermTest(unittest.TestCase):
    def test_the_named_first_guesses(self):
        self.assertEqual(fig("te_pa_w_dom_lawful"), 0.2)
        self.assertEqual(fig("te_pa_w_dom_unlawful"), -0.3)
        self.assertEqual(fig("te_pa_w_dom_bold_unafraid"), 100)
        # asymmetric on purpose (the owner's standing preference: never a mirrored pair)
        self.assertNotEqual(fig("te_pa_w_dom_lawful"), -fig("te_pa_w_dom_unlawful"))
        src = text(GOAL_VALUES)
        head = src[:src.index("te_pa_w_dom_lawful = ")]
        self.assertIn("first guess", head[-900:])
        self.assertIn("in inverse proportion to their boldness", head[-900:])

    def test_the_timidity_factor_is_held_to_0_1_and_falls_with_the_pages_boldness(self):
        ops = list(items(values()["te_pa_w_dom_timid_value"][1]))
        self.assertEqual([(k, v) for k, _o, v in ops[-2:]], [("min", "0"), ("max", "1")])
        for page_bold, want in ((0, 1.0), (15, 0.85), (40, 0.6), (70, 0.3), (100, 0.0)):
            # the temperament set against the grain each time: the factor must not follow it
            for bold in (-1, 0, 1):
                with self.subTest(page_bold=page_bold, bold=bold):
                    self.assertAlmostEqual(timid(page_bold, bold), want, places=6)
        # the page's Boldness runs 0-100, so the factor spans its whole 0-1
        bold = list(items(values()["te_pa_ladder_bold_value"][1]))
        self.assertEqual([(k, v) for k, _o, v in bold[-2:]], [("min", "0"), ("max", "100")])

    def test_the_factor_reads_the_pages_boldness_evaluated_at_the_turn(self):
        # The owner's ruling (2026-12-04): the firm page's 0-100 Boldness, not the temperament. Evaluated, not the
        # stored total (te_pa_ladder_bold: last written at the last row sync, with last year's temperament and Market
        # Power, unset-to-default on a firm's first turn), and the firm's own, not the row's as the state can know it.
        body = body_of("te_pa_w_dom_timid_value")
        self.assertIn("subtract = { value = te_pa_ladder_bold_value divide = te_pa_w_dom_bold_unafraid }", body)
        for wrong in ("te_pa_v_bold", "te_pa_v_bold_t", "var:te_pa_ladder_bold", "te_pa_ladder_bold_shown",
                      "te_pa_r_ladder_bold", "te_pa_boldness_value"):
            with self.subTest(wrong=wrong):
                self.assertNotRegex(body, rf"\b{re.escape(wrong)}\b")
        # the temperament's own term in the weight stays: every goal weight reads it
        self.assertIn("add = { value = te_pa_v_bold multiply = te_pa_w_dom_bold }", body_of("te_pa_w_dominance_value"))

    def test_the_weight_across_laws_and_readings(self):
        for antitrust, economy, utility, champ, charter in itertools.product(
                ANTITRUST, ECONOMY, (False, True), (False, True), (False, True)):
            reg = regime(antitrust, economy, utility, champ, charter)
            for (bold, page_bold), cond, cycle in itertools.product(BOLD_PAIRS, (-1, 0, 1), (-1, 0, 1)):
                with self.subTest(antitrust=antitrust, economy=economy, utility=utility, champ=champ,
                                  charter=charter, bold=bold, page_bold=page_bold, cond=cond, cycle=cycle):
                    got = weight(bold, page_bold, cond, cycle, antitrust, economy, utility, champ, charter)
                    self.assertAlmostEqual(got, model(bold, page_bold, cond, cycle, reg), places=6)

    def test_the_worked_figures(self):
        # The PR's table: a firm neither prosperous nor failing, in neither a boom nor a slump. Rows by the
        # executive's temperament (before: 0.7, 1.0, 1.3), columns by the page's Boldness under an unlawful cartel.
        before = {-1: 0.7, 0: 1.0, 1: 1.3}
        lawful = {-1: 0.9, 0: 1.2, 1: 1.5}
        unlawful = {-1: {0: 0.5, 40: 0.52, 70: 0.61, 100: 0.7},
                    0: {0: 0.7, 40: 0.82, 70: 0.91, 100: 1.0},
                    1: {0: 1.0, 40: 1.12, 70: 1.21, 100: 1.3}}
        for bold in (-1, 0, 1):
            for page_bold in (0, 40, 70, 100):
                with self.subTest(bold=bold, page_bold=page_bold):
                    self.assertAlmostEqual(weight(bold, page_bold, antitrust="law_freedom_of_contract"),
                                           lawful[bold], places=6)
                    self.assertAlmostEqual(weight(bold, page_bold, antitrust="law_trust_busting"),
                                           unlawful[bold][page_bold], places=6)
                    self.assertAlmostEqual(weight(bold, page_bold, antitrust="law_command_cooperative_economy"),
                                           before[bold], places=6)
        # a cautious executive at Boldness 0 reads 0.4 before the clamp: the clamp binds
        self.assertAlmostEqual(weight(-1, 0, antitrust="law_trust_busting"), 0.5, places=6)
        # a firm at Boldness 100 is not put off at all, whatever its executive
        for bold in (-1, 0, 1):
            self.assertAlmostEqual(weight(bold, 100, antitrust="law_trust_busting"),
                                   weight(bold, 100, antitrust="law_command_cooperative_economy"), places=6)

    def test_a_ban_adds_neither_term(self):
        # Freedom of Contract or a charter under an economy that has ended private ownership: banned, no +0.2
        for economy in ("law_command_economy", "law_cooperative_ownership"):
            for antitrust, charter in (("law_freedom_of_contract", False), ("law_trust_busting", True)):
                with self.subTest(economy=economy, antitrust=antitrust, charter=charter):
                    self.assertAlmostEqual(weight(0, 0, antitrust=antitrust, economy=economy, charter=charter), 1.0,
                                           places=6)
        self.assertAlmostEqual(weight(-1, 0, antitrust="law_command_cooperative_economy", charter=True), 0.7, places=6)

    def test_the_posture_arm_counts(self):
        # The decision (pr_body.md): the weight reads te_pa_cartel_lawful whole, so Favoring a firm under Dirigiste
        # Policy makes its cartel lawful for the weight too, as it does for its status on the card.
        self.assertAlmostEqual(weight(0, 40, antitrust="law_dirigisme", champ=True), 1.2, places=6)
        self.assertAlmostEqual(weight(0, 40, antitrust="law_dirigisme", champ=False), 0.82, places=6)
        body = body_of("te_pa_w_dominance_value")
        self.assertIn("if = { limit = { te_pa_cartel_lawful = yes } add = te_pa_w_dom_lawful }", body)
        self.assertIn("else_if = { limit = { te_pa_cartel_banned = no } add = { value = te_pa_w_dom_unlawful "
                      "multiply = te_pa_w_dom_timid_value } }", body)


class BoldnessFeedTest(unittest.TestCase):
    """The page's Boldness evaluated from its terms (te_pa_protect_values.txt): Market Power and Grievance raise it,
    so a large firm and a firm the government has ruled against are put off less by the law. The terms read in the
    country (the swing, Funds against the treasury, the state's reach) are given as figures."""

    def page_bold(self, power=0.0, griev=0.0, temper=0.0, attach=0.0, cn_yield=0.0, swing=0.0, funds=0.0,
                  reach=0.0, entr=0.0, favor=0.0) -> float:
        env = {"te_pa_v_bold_t": temper, "te_pa_v_power": power, "te_pa_v_griev": griev, "te_pa_v_attach": attach,
               "te_pa_v_cn_yield": cn_yield, "te_pa_bd_swing_value": swing, "te_pa_bd_funds_value": funds,
               "te_pa_bd_reach_value": reach, "te_pa_gen_pv_entr_value": entr, "te_pa_v_fv": favor}
        return DomEval(env).num("te_pa_ladder_bold_value")

    def unlawful_term(self, **kw) -> float:
        lb = self.page_bold(**kw)
        return weight(0, lb, antitrust="law_trust_busting") - weight(0, lb, antitrust="law_command_cooperative_economy")

    def test_the_terms_in_points(self):
        # base 40, less 10 for nothing abroad
        self.assertAlmostEqual(self.page_bold(), 30, places=6)
        self.assertAlmostEqual(self.page_bold(power=1) - self.page_bold(), 20, places=6)
        self.assertAlmostEqual(self.page_bold(griev=1) - self.page_bold(), 8, places=6)
        self.assertAlmostEqual(self.page_bold(temper=1) - self.page_bold(), 25, places=6)
        # outside an answer to Forbid this Forbid's Grievance is not counted (te_pa_ld_now unset at a turn)
        self.assertAlmostEqual(self.page_bold(griev=2), 46, places=6)
        # the privileges spec (§ 5.2): Entrenchment, convex (0, 5, 15, 35 and 65 at 0 to 4), and Favor, a tenth of it
        # off, at most 10
        for entr, pts in ((0, 0), (0.5, 2.5), (1, 5), (1.5, 10), (2, 15), (2.5, 25), (3, 35), (4, 65), (6, 65)):
            with self.subTest(entr=entr):
                self.assertAlmostEqual(self.page_bold(entr=entr) - self.page_bold(), pts, places=6)
        for favor, pts in ((0, 0), (20, -2), (55, -5.5), (100, -10)):
            with self.subTest(favor=favor):
                self.assertAlmostEqual(self.page_bold(power=2, favor=favor) - self.page_bold(power=2), pts, places=6)

    def test_market_power_and_grievance_soften_the_deterrent(self):
        base = self.unlawful_term()
        self.assertAlmostEqual(base, -0.21, places=6)
        # Market Power 1: 20 points, so 0.06 less of the term (Dominance's pressure is Market Power x 100)
        self.assertAlmostEqual(self.unlawful_term(power=1) - base, 0.06, places=6)
        # a Grievance: 8 points, 0.024 less
        self.assertAlmostEqual(self.unlawful_term(griev=1) - base, 0.024, places=6)
        # nothing runs away: the term never turns positive, and at Boldness 100 the weight is the old one
        for power, griev in ((1, 0), (1, 5), (1, 20), (0, 50)):
            with self.subTest(power=power, griev=griev):
                term = self.unlawful_term(power=power, griev=griev)
                self.assertLessEqual(term, 0)
                self.assertGreaterEqual(term, fig("te_pa_w_dom_unlawful"))
        self.assertAlmostEqual(self.unlawful_term(power=1, griev=20), 0.0, places=6)


class ScopeTest(unittest.TestCase):
    def test_the_weight_is_read_only_at_the_firms_turn(self):
        # te_pa_w_<g>_value is set once, by te_pa_score_one, in the firm's own scope; nothing else reads the Dominance
        # weight's value (a GUI or loc read from another scope would read te_pa_cartel_lawful's owner wrongly), and
        # nothing else reads its timidity factor.
        for path in [*ROOT.joinpath("common").rglob("*.txt"), *ROOT.joinpath("gui").rglob("*.gui"),
                     *ROOT.joinpath("localization", "english").rglob("*.yml")]:
            src = path.read_text(encoding="utf-8-sig")
            rel = path.relative_to(ROOT).as_posix()
            with self.subTest(file=rel):
                if rel == GOAL_VALUES:
                    self.assertEqual(src.count("te_pa_w_dominance_value"), 1)
                    self.assertEqual(src.count("multiply = te_pa_w_dom_timid_value"), 1)
                else:
                    self.assertNotIn("te_pa_w_dominance_value", src)
                    self.assertNotIn("multiply = te_pa_w_dom_timid_value", src)
        score_one = re.sub(r"\s+", " ", text(GOAL_EFFECTS))
        self.assertIn("set_variable = { name = te_pa_w_$G$ value = te_pa_w_$G$_value }", score_one)

    def test_what_the_weight_reads_is_written_earlier_in_the_turn(self):
        core = text(CORE_EFFECTS)
        turn = core[core.index("te_pa_turn = {"):]
        turn = turn[:turn.index("\n}\n")]
        at = turn.index("te_pa_score_goals = yes")
        # the sector features (te_pa_cartel_utility) and the AI's posture come before the scores
        self.assertLess(turn.index("te_pa_gen_assess = yes"), at)
        self.assertLess(turn.index("te_pa_ai_posture = yes"), at)
        # Boldness's own readings this turn: Grievance faded, Market Power, the executive's temperament and attachment
        for step in ("te_pa_griev_fade_year = yes", "te_pa_read_power = yes", "te_pa_read_temperament = yes"):
            with self.subTest(step=step):
                self.assertLess(turn.index(step), at)
        # the page's figure is written from the same readings by the turn's closing row sync (te_pa_bd_write)
        self.assertGreater(turn.index("te_pa_row_sync = yes"), at)
        self.assertIn("te_pa_bd_write = yes", core[core.index("te_pa_row_sync = {"):])
        # the trigger chain reads only the firm, its owner and their variables: no saved scope, no ROOT
        for name in ("te_pa_cartel_lawful", "te_pa_cartel_banned", "te_pa_cartel_utility"):
            with self.subTest(trigger=name):
                body = str(triggers()[name][1])
                self.assertNotIn("scope:", body)
                self.assertNotIn("root", body.lower())

    def test_boldness_reads_no_ladder_state_at_a_turn(self):
        # Boldness's reach term reads scope:te_pa_ld_state, the concession in question, when it exists, else the most
        # troubled concession; its Grievance term adds this Forbid's point while te_pa_ld_now is 1. Only the ladder
        # after Forbid saves the one and sets the other (and clears it at once), so at a yearly turn the weight reads
        # what the firm page reads: the most troubled concession, no Forbid point.
        hits = []
        for path in [*ROOT.joinpath("common").rglob("*.txt"), *ROOT.joinpath("events").rglob("*.txt")]:
            src = path.read_text(encoding="utf-8-sig")
            if "save_scope_as = te_pa_ld_state" in src or "name = te_pa_ld_now value" in src:
                hits.append(path.relative_to(ROOT).as_posix())
        self.assertEqual(hits, [PROTECT_EFFECTS])
        climb = text(PROTECT_EFFECTS)
        climb = climb[climb.index("\nte_pa_ld_climb = {"):]
        climb = re.sub(r"\s+", " ", climb[:climb.index("\n}\n")])
        self.assertIn("save_scope_as = te_pa_ld_state", climb)
        self.assertIn("set_variable = { name = te_pa_ld_now value = 1 } set_variable = { name = te_pa_ld_bold value = "
                      "te_pa_ladder_bold_value } remove_variable = te_pa_ld_now", climb)
        self.assertEqual(text(PROTECT_EFFECTS).count("save_scope_as = te_pa_ld_state"), 1)


class ConceptTest(unittest.TestCase):
    def test_the_concept_says_what_the_code_does(self):
        line = next(ln for ln in text(CONCEPTS).splitlines() if ln.startswith(" concept_te_pa_goal_dominance_desc:"))
        # The goal concepts are held to 500 rendered characters (test_private_actors_window.GoalConceptTest), which left
        # this one room for a sentence: the law's direction and Boldness's part are the guide's (03-economy.md's goal
        # table) and the system doc's.
        self.assertTrue(line.rstrip().endswith('The antitrust law sways it too."'), line)
        self.assertGreater(fig("te_pa_w_dom_lawful"), 0)
        self.assertLess(fig("te_pa_w_dom_unlawful"), 0)
        self.assertGreater(timid(0), timid(100))
        self.assertEqual(timid(100), 0)


if __name__ == "__main__":
    unittest.main()
