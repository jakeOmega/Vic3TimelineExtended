"""Private Actors, the chassis (docs/systems/mod_systems/private_actors.md; plan Task 2).

What is pinned here:

- each goal's pressure is clamped to 0-100 and each weight to 0.5-1.5, and Survival passes 80 only when prosperity is
  low and falling (spec § 5.2a);
- the score is pressure times weight, with the +15 for the goal held only while it has a pressure, and the goal held
  is weighed first so a tie keeps it (§ 4.2, § 5.2a);
- the game rule is read only through te_pa_on;
- every te_pa_r_ variable read anywhere (the tab, its loc) is one te_pa_row_sync writes;
- the teardown removes every static modifier the system applies (none yet; the test holds later tasks to it);
- every ledger verb and every reason code has its loc line;
- every order_by in a te_pa_ script file names a script value the mod or vanilla defines, or an engine trigger that
  reads as a number (an undefined name is an error.log line, "Cannot read [X] as a script value", and the order
  falls back to none: te_pa_party_gov_clout was one, smoke run of 2026-11-28).

Run: .venv/bin/python -m pytest test_private_actors.py -q
"""

import json
import re
import unittest
from pathlib import Path

from paradox_file_parser import ParadoxFileParser

ROOT = Path(__file__).resolve().parent
CORE = "common/scripted_effects/te_pa_core_effects.txt"
GOALS = "common/scripted_effects/te_pa_goals_effects.txt"
LEDGER = "common/scripted_effects/te_pa_ledger_effects.txt"
CORE_VALUES = "common/script_values/te_pa_core_values.txt"
GOAL_VALUES = "common/script_values/te_pa_goals_values.txt"
CUSTOM_LOC = "common/customizable_localization/te_pa_custom_loc.txt"
RULE_TRIGGERS = "common/scripted_triggers/te_pa_rule_triggers.txt"

GOAL_CODES = {"inputs": 1, "market": 2, "abroad": 3, "law": 4, "dominance": 5, "labor": 6, "tech": 7, "survival": 8}


def parse(rel: str) -> dict:
    p = ParadoxFileParser()
    text = (ROOT / rel).read_text(encoding="utf-8-sig")
    return p.parse_object(p.tokenize("{" + text + "}"))[0]


def items(node):
    """A block's (key, value) pairs in order: the parser gives a list of one-key dicts where a key repeats."""
    for part in node if isinstance(node, list) else [node]:
        if isinstance(part, dict):
            for key, (_op, value) in part.items():
                yield key, value


def walk(node):
    for key, value in items(node):
        yield key, value
        if isinstance(value, (dict, list)):
            yield from walk(value)


def te_pa_files(*dirs: str, generated: bool = False) -> list[Path]:
    out = []
    for d in dirs:
        for path in sorted((ROOT / d).glob("te_pa_*.txt")):
            if generated or "_gen_" not in path.name:
                out.append(path)
    return out


def number(values: dict, name: str) -> float:
    return float(values[name][1])


class PressureAndWeightTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.values = parse(GOAL_VALUES)

    def test_the_scale_constants(self):
        self.assertEqual(number(self.values, "te_pa_pressure_max"), 100)
        self.assertEqual(number(self.values, "te_pa_weight_min"), 0.5)
        self.assertEqual(number(self.values, "te_pa_weight_max"), 1.5)

    def test_every_pressure_ends_clamped_to_0_100(self):
        for goal in GOAL_CODES:
            with self.subTest(goal=goal):
                ops = list(items(self.values[f"te_pa_p_{goal}_value"][1]))
                self.assertEqual(ops[-2:], [("min", "0"), ("max", "te_pa_pressure_max")])

    def test_every_weight_ends_clamped_to_half_and_one_and_a_half(self):
        for goal in GOAL_CODES:
            with self.subTest(goal=goal):
                ops = list(items(self.values[f"te_pa_w_{goal}_value"][1]))
                self.assertEqual(ops[-2:], [("min", "te_pa_weight_min"), ("max", "te_pa_weight_max")])
                # each starts from 1: value = 1, or (Labor peace) the shift then add = 1
                self.assertTrue(ops[0] == ("value", "1") or ("add", "1") in ops, ops)

    def test_survival_passes_80_only_when_low_and_falling(self):
        v = self.values
        low = number(v, "te_pa_p_surv_low_line") * number(v, "te_pa_p_surv_low_per")
        others = number(v, "te_pa_p_surv_months_max") + number(v, "te_pa_p_surv_slump") + number(v, "te_pa_p_surv_law")
        self.assertLessEqual(low + others, 80, "without the fall the parts must stay at 80 or under")
        self.assertGreater(low + others + number(v, "te_pa_p_surv_falling"), 80)
        self.assertLessEqual(number(v, "te_pa_p_surv_falling") + others, 80, "a fall without low prosperity counts nothing")
        body = v["te_pa_p_survival_value"][1]
        ops = list(items(body))
        self.assertEqual(ops[0], ("value", "0"))
        # every addition sits inside the one branch for a firm that is not prosperous
        guarded = [val for key, val in ops if key == "if"]
        self.assertEqual(len(guarded), 1)
        limit = dict(items(guarded[0]))["limit"]
        self.assertIn(("company_is_prosperous", "no"), list(items(limit)))
        self.assertNotIn("add", [key for key, _ in ops])
        # the fall is counted only below the line
        inner = [val for key, val in items(guarded[0]) if key == "if"]
        falling = next(b for b in inner if ("add", "te_pa_p_surv_falling") in list(items(b)))
        conditions = list(items(dict(items(falling))["limit"]))
        self.assertIn("company_prosperity", [k for k, _ in conditions])
        self.assertIn("te_pa_prosperity_change", [k for k, _ in conditions])

    def test_dominance_is_chosen_a_little_less(self):
        # The owner, 2026-11-29: "I think dominance might be a bit overrepresented still. I don't think it needs a
        # huge rebalance, but a tweak may be nice." The coordinator's sizes, which the owner accepted: Market Power 0.5
        # reads 50 and 1 the full 100 (125 read 0.4 as 50), and a prosperous firm's weight on it +0.15 (was 0.3).
        self.assertEqual(number(self.values, "te_pa_p_dom_scale"), 100)
        self.assertEqual(number(self.values, "te_pa_w_dom_prosperous"), 0.15)
        self.assertEqual(list(items(self.values["te_pa_p_dom_power"][1])),
                         [("value", "te_pa_v_power"), ("multiply", "te_pa_p_dom_scale")])
        # a prosperous firm still weighs it no more than a fully bold one does
        self.assertLess(number(self.values, "te_pa_w_dom_prosperous"), number(self.values, "te_pa_w_dom_bold"))

    def test_dominance_reads_0_where_no_verb_serves_it(self):
        ops = list(items(self.values["te_pa_p_dominance_value"][1]))
        branch = next(val for key, val in ops if key == "if")
        self.assertIn(("value", "0"), list(items(branch)))
        self.assertIn("te_pa_dominance_illegal", str(dict(items(branch))["limit"]))
        illegal = parse("common/scripted_triggers/te_pa_core_triggers.txt")["te_pa_dominance_illegal"][1]
        text = str(illegal)
        self.assertIn("te_pa_private_ownership_ended", text)
        self.assertIn("law_type:law_command_cooperative_economy", text)
        ended = str(parse("common/scripted_triggers/te_pa_core_triggers.txt")["te_pa_private_ownership_ended"][1])
        self.assertIn("law_type:law_command_economy", ended)
        self.assertIn("law_type:law_cooperative_ownership", ended)


class ChanceTest(unittest.TestCase):
    """The owner, 2026-11-29: "a bit of randomness to it - small compared to the real causes, but enough to
    occasionally be the difference between close options. Since the choice is sticky, that shouldn't lead to flip
    flopping I think." Each turn a goal with a pressure above 0 adds a roll of at most te_pa_goal_chance (5, the
    coordinator's size) either way, stored on the firm as te_pa_n_<g>."""

    @classmethod
    def setUpClass(cls):
        cls.effects = parse(GOALS)
        cls.core_values = parse(CORE_VALUES)
        cls.text = (ROOT / GOALS).read_text(encoding="utf-8-sig")

    def test_twice_the_chance_stays_under_the_held_bonus(self):
        chance = number(self.core_values, "te_pa_goal_chance")
        bonus = number(self.core_values, "te_pa_goal_held_bonus")
        self.assertEqual(chance, 5)
        self.assertLess(2 * chance, bonus,
                        "te_pa_goal_chance x 2 must stay under te_pa_goal_held_bonus: a challenger must truly lead the "
                        "held goal by more than the bonus less twice the chance to win, and the old goal must lead "
                        "by as much to win back, so chance alone never flips a firm back and forth")

    def test_the_roll_is_only_for_a_goal_with_a_pressure(self):
        ops = list(items(self.effects["te_pa_score_one"][1]))
        keys = [k for k, _ in ops]
        # zeroed first, then rolled and added inside the one branch for a pressure above 0, after the held bonus
        zero = keys.index("set_variable", 3)
        self.assertEqual(dict(items(ops[zero][1])), {"name": "te_pa_n_$G$", "value": "0"})
        branches = [v for k, v in ops if k == "if"]
        self.assertEqual(len(branches), 2)
        roll = list(items(branches[1]))
        self.assertEqual(list(items(dict(roll)["limit"])), [("var:te_pa_p_$G$", "0")])
        self.assertIn("var:te_pa_p_$G$ > 0 }\n\t\tte_pa_goal_chance_roll = { G = $G$ }", self.text)
        self.assertEqual([k for k, _ in roll], ["limit", "te_pa_goal_chance_roll", "change_variable"])
        self.assertEqual(dict(items(dict(roll)["change_variable"])), {"name": "te_pa_s_$G$", "add": "var:te_pa_n_$G$"})
        self.assertLess(keys.index("if"), zero)

    def test_the_roll_is_even_and_bounded_by_the_named_value(self):
        ops = list(items(self.effects["te_pa_goal_chance_roll"][1]))
        self.assertEqual([k for k, _ in ops], ["random_list", "change_variable"])
        self.assertEqual(dict(items(ops[1][1])), {"name": "te_pa_n_$G$", "multiply": "te_pa_goal_chance"})
        branches = list(items(ops[0][1]))
        self.assertGreaterEqual(len(branches), 5)
        self.assertEqual({w for w, _ in branches}, {"1"}, "every step weighs the same (a random_list's keys are weights)")
        steps = []
        for _w, body in branches:
            sets = [dict(items(v)) for k, v in items(body) if k == "set_variable"]
            self.assertEqual(len(sets), 1)
            self.assertEqual(sets[0]["name"], "te_pa_n_$G$")
            steps.append(float(sets[0]["value"]))
        self.assertEqual(steps, sorted(steps))
        self.assertEqual((steps[0], steps[-1]), (-1.0, 1.0), "the steps span -1 to 1, so the roll is at most the value")
        gaps = {round(b - a, 6) for a, b in zip(steps, steps[1:])}
        self.assertEqual(len(gaps), 1, "the steps are evenly spaced")
        self.assertEqual(steps, [-s for s in reversed(steps)])

    def test_the_roll_is_drawn_once_a_turn(self):
        # te_pa_score_goals has one caller, the turn, which a firm takes once in twelve months; nothing else rolls
        callers, rollers = [], []
        for folder in ("common", "events"):
            for path in sorted((ROOT / folder).rglob("*.txt")):
                body = path.read_text(encoding="utf-8-sig")
                callers += [path.name for _ in re.finditer(r"\bte_pa_score_goals = yes", body)]
                rollers += [path.name for _ in re.finditer(r"\bte_pa_goal_chance_roll = \{", body)]
        self.assertEqual(callers, ["te_pa_core_effects.txt"])
        self.assertEqual(rollers, ["te_pa_goals_effects.txt", "te_pa_goals_effects.txt"])  # its definition and call
        turn = parse(CORE)["te_pa_turn"][1]
        self.assertEqual([k for k, _ in items(turn)].count("te_pa_score_goals"), 1)
        # the choice and every later reader read the stored score, with its chance in it
        for name in ("te_pa_choose_held", "te_pa_choose_one"):
            self.assertIn("var:te_pa_s_$G$", str(self.effects[name][1]))
        self.assertNotIn("te_pa_goal_chance_roll", str(self.effects["te_pa_choose_goal"][1]))

    def test_chance_alone_never_flips_a_firm_back_and_forth(self):
        """The choice with its chance, run in Python: two goals of equal true score, the held one keeps it whatever
        the rolls; a challenger takes it only with a true lead of more than the bonus less twice the chance, and the
        old goal takes it back only with as much."""
        chance = number(self.core_values, "te_pa_goal_chance")
        bonus = number(self.core_values, "te_pa_goal_held_bonus")
        rolls = [chance * s / 10 for s in range(-10, 11)]
        margin = bonus - 2 * chance

        def can_win(challenger, held):
            return any(challenger + a > held + bonus + b for a in rolls for b in rolls)

        for held_true in (20.0, 60.0, 100.0):
            self.assertFalse(can_win(held_true, held_true))
            self.assertFalse(can_win(held_true + margin, held_true))
            self.assertTrue(can_win(held_true + margin + 0.5, held_true))


class ScoreTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.effects = parse(GOALS)
        cls.core_values = parse(CORE_VALUES)

    def test_the_held_goal_bonus_is_15(self):
        self.assertEqual(number(self.core_values, "te_pa_goal_held_bonus"), 15)

    def test_score_is_pressure_times_weight_plus_the_bonus_for_the_goal_held(self):
        ops = list(items(self.effects["te_pa_score_one"][1]))
        sets = [dict(items(val)) for key, val in ops if key == "set_variable"]
        self.assertEqual([(s["name"], s["value"]) for s in sets], [
            ("te_pa_p_$G$", "te_pa_p_$G$_value"),
            ("te_pa_w_$G$", "te_pa_w_$G$_value"),
            ("te_pa_s_$G$", "var:te_pa_p_$G$"),
            ("te_pa_n_$G$", "0"),     # this turn's chance, rolled below for a goal with a pressure (ChanceTest)
        ])
        changes = [dict(items(val)) for key, val in ops if key == "change_variable"]
        self.assertEqual(changes, [{"name": "te_pa_s_$G$", "multiply": "var:te_pa_w_$G$"}])
        bonus = next(val for key, val in ops if key == "if")
        limit = list(items(dict(items(bonus))["limit"]))
        self.assertIn(("var:te_pa_goal", "$CODE$"), limit)  # ?= : the goal held
        self.assertIn(("var:te_pa_p_$G$", "0"), limit)       # > 0 : a goal with no pressure gets no bonus
        self.assertEqual(dict(items(dict(items(bonus))["change_variable"])),
                         {"name": "te_pa_s_$G$", "add": "te_pa_goal_held_bonus"})
        text = (ROOT / GOALS).read_text(encoding="utf-8-sig")
        self.assertIn("var:te_pa_goal ?= $CODE$", text)
        self.assertIn("var:te_pa_p_$G$ > 0", text)

    def test_an_unknown_type_scores_no_chance(self):
        sets = {dict(items(v))["name"]: dict(items(v))["value"]
                for k, v in items(self.effects["te_pa_score_zero_one"][1]) if k == "set_variable"}
        self.assertEqual(sets, {"te_pa_p_$G$": "0", "te_pa_w_$G$": "1", "te_pa_n_$G$": "0", "te_pa_s_$G$": "0"})

    def test_every_goal_is_scored_with_its_code(self):
        known = dict(items(self.effects["te_pa_score_goals"][1]))["if"]
        calls = [dict(items(val)) for key, val in items(known) if key == "te_pa_score_one"]
        self.assertEqual({c["G"]: int(c["CODE"]) for c in calls}, GOAL_CODES)

    def test_the_held_goal_is_weighed_first_and_must_be_beaten(self):
        ops = [key for key, _ in items(self.effects["te_pa_choose_goal"][1])]
        held = [i for i, k in enumerate(ops) if k == "te_pa_choose_held"]
        others = [i for i, k in enumerate(ops) if k == "te_pa_choose_one"]
        self.assertEqual(len(held), 8)
        self.assertEqual(len(others), 8)
        self.assertLess(max(held), min(others))
        for name in ("te_pa_choose_held", "te_pa_choose_one"):
            calls = [dict(items(val)) for key, val in items(self.effects["te_pa_choose_goal"][1]) if key == name]
            self.assertEqual({c["G"]: int(c["CODE"]) for c in calls}, GOAL_CODES)
        text = (ROOT / GOALS).read_text(encoding="utf-8-sig")
        for name, test in (("te_pa_choose_one", "var:te_pa_s_$G$ > local_var:te_pa_best_s"),
                           ("te_pa_choose_held", "var:te_pa_s_$G$ > 0")):
            body = text[re.search(rf"^{name} = {{", text, re.M).start():]
            self.assertIn(test, body[:body.index("\n}\n")], name)

    def test_a_simulated_choice_keeps_the_goal_held_on_a_tie_and_drops_it_when_beaten(self):
        """The choice as written, run in Python on a few cases."""
        bonus = number(self.core_values, "te_pa_goal_held_bonus")

        def choose(pressures, weights, held):
            scores = {g: pressures[g] * weights[g] + (bonus if GOAL_CODES[g] == held and pressures[g] > 0 else 0)
                      for g in GOAL_CODES}
            best_s, best_g = 0, 0
            for g, code in GOAL_CODES.items():
                if code == held and scores[g] > 0:
                    best_s, best_g = scores[g], code
            for g, code in GOAL_CODES.items():
                if scores[g] > best_s:
                    best_s, best_g = scores[g], code
            return best_g

        flat = {g: 1.0 for g in GOAL_CODES}
        zero = {g: 0.0 for g in GOAL_CODES}
        self.assertEqual(choose({**zero, "inputs": 40, "market": 50}, flat, 1), 1)  # 40 + 15 beats 50
        self.assertEqual(choose({**zero, "inputs": 40, "market": 56}, flat, 1), 2)  # 56 beats 55
        self.assertEqual(choose({**zero, "inputs": 40, "market": 55}, flat, 1), 1)  # a tie keeps it
        self.assertEqual(choose({**zero, "market": 10}, flat, 3), 2)                # no pressure, no bonus
        self.assertEqual(choose(zero, flat, 4), 0)                                  # nothing presses: no goal


class RuleTest(unittest.TestCase):
    def test_the_rule_is_read_only_through_te_pa_on(self):
        files = set()
        for root in ("common", "events", "gui"):
            for path in (ROOT / root).rglob("*"):
                if path.suffix in (".txt", ".gui") and path.is_file():
                    text = path.read_text(encoding="utf-8-sig", errors="replace")
                    if re.search(r"has_game_rule\s*=\s*te_private_actors_", text):
                        files.add(str(path.relative_to(ROOT)))
        self.assertEqual(files, {RULE_TRIGGERS})
        trigger = list(items(parse(RULE_TRIGGERS)["te_pa_on"][1]))
        self.assertEqual(trigger, [("has_game_rule", "te_private_actors_enabled")])

    def test_the_rule_and_its_settings(self):
        rules = parse("common/game_rules/extra_game_rules.txt")["te_private_actors_rule"][1]
        body = dict(items(rules))
        self.assertEqual(body["default"], "te_private_actors_disabled")
        self.assertEqual({k for k in body if k != "default"}, {"te_private_actors_disabled", "te_private_actors_enabled"})

    def test_the_monthly_pulse_runs_the_teardown_alone_when_the_rule_is_off(self):
        monthly = list(items(parse(CORE)["te_pa_monthly"][1]))
        first = dict(items(monthly[0][1]))
        self.assertEqual(monthly[0][0], "if")
        self.assertEqual(list(items(first["limit"])), [("te_pa_on", "no")])
        inner = dict(items(first["if"]))
        self.assertEqual([k for k in inner if k != "limit"], ["te_pa_teardown"])

    def test_a_country_with_no_state_takes_no_step(self):
        # The 2026-11-29 run: a country that lost every state while its war ran on stays in the game with no market
        # and no capital (docs/vanilla/vanilla_known_bugs.md). The rule-on branch asks for a state and a market
        # first, and the turn and the quarter are called from nowhere else, so its firms take neither.
        monthly = list(items(parse(CORE)["te_pa_monthly"][1]))
        self.assertEqual([k for k, _ in monthly], ["if", "else_if", "else_if"])
        branch = list(items(monthly[1][1]))
        self.assertEqual(branch[0][0], "limit")
        self.assertEqual(list(items(branch[0][1])), [("is_country_alive", "yes"), ("exists", "market")])
        # such a country's Concession Subsidies come off there: its quarter, their one refresh site, never comes
        # (the Concessions track's C3; the reviewers' item 6, 2026-11-29)
        last = list(items(monthly[2][1]))
        self.assertEqual(last, [("limit", {"has_modifier": ("=", "te_pa_cn_host_privileges")}),
                                ("remove_modifier", "te_pa_cn_host_privileges"),
                                ("te_pa_drop", {"VAR": ("=", "te_pa_cn_priv_wk")})])
        text = block(CORE, "te_pa_monthly")
        guarded = text[text.index("else_if = {"):text.rindex("else_if = {")]
        for call in ("te_pa_turn = yes", "te_pa_quarter = yes"):
            self.assertIn(call, guarded)
            callers = [(path.name, n) for path in sorted((ROOT / "common").rglob("*.txt")) + sorted(
                (ROOT / "events").rglob("*.txt"))
                for n, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1)
                if line.strip() == call]
            self.assertEqual(len(callers), 1, (call, callers))


class RowsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        core = parse(CORE)
        sync = core["te_pa_row_sync"][1]
        cls.written = set()
        # Organizations A1a: the sync's movement branch calls te_pa_org_row_copy for an organization, which copies its
        # network and wing through te_pa_org_row_hold (H = cell, arm); their writes are the sync's.
        org_text = (ROOT / "common/scripted_effects/te_pa_org_effects.txt").read_text(encoding="utf-8-sig")
        bodies = [sync]
        for h in ("cell", "arm"):
            p = ParadoxFileParser()
            bodies.append(p.parse_object(p.tokenize("{" + org_text.replace("$H$", h) + "}"))[0]["te_pa_org_row_hold"][1])
        p = ParadoxFileParser()
        org_parsed = p.parse_object(p.tokenize("{" + org_text + "}"))[0]
        bodies.append(org_parsed["te_pa_org_row_copy"][1])
        # F7.2 of the Byzantium play-test feedback: te_pa_org_row_copy calls te_pa_org_row_top_terms, the two terms the
        # page's sentence names (te_pa_r_ml_top1, te_pa_r_ml_top2)
        bodies.append(org_parsed["te_pa_org_row_top_terms"][1])
        # the owner, 2026-12-08 (the movement page's Aims): te_pa_org_row_copy calls te_pa_org_aim_copy = { G = <aim> }
        # once an aim, which copies its points, weight, score and need to te_pa_r_<p|w|s|n>_<aim>
        aims = [dict(items(v))["G"] for k, v in walk(org_parsed["te_pa_org_row_copy"][1]) if k == "te_pa_org_aim_copy"]
        assert len(aims) == 8, aims
        for g in aims:
            p = ParadoxFileParser()
            bodies.append(p.parse_object(p.tokenize("{" + org_text.replace("$G$", g) + "}"))[0]["te_pa_org_aim_copy"][1])
        # Organizations A2a: te_pa_org_row_copy ends with te_pa_orgv_row_copy (its aim and its years shut out)
        orgv_text = (ROOT / "common/scripted_effects/te_pa_orgv_effects.txt").read_text(encoding="utf-8-sig")
        p = ParadoxFileParser()
        bodies.append(p.parse_object(p.tokenize("{" + orgv_text + "}"))[0]["te_pa_orgv_row_copy"][1])
        # P2 of the 2026-12-03 play-test notes: What Our Firms Want's names are written in the sync's firm branch
        # Holding requests step 5: te_pa_org_row_copy calls te_pa_lc_row_copy, the Locals card's cap and switches; the
        # head's count and strongest are written where the card refresh lists the rows (te_pa_k_lc_mv,
        # head_zero and head_add, the interface review's F)
        lc_text = (ROOT / "common/scripted_effects/te_pa_lc_effects.txt").read_text(encoding="utf-8-sig")
        lc_text = lc_text.replace("$MV$", "movement_labor")
        p = ParadoxFileParser()
        lc_parsed = p.parse_object(p.tokenize("{" + lc_text + "}"))[0]
        bodies.append(lc_parsed["te_pa_lc_row_copy"][1])
        card_text = (ROOT / "common/scripted_effects/te_pa_card_effects.txt").read_text(encoding="utf-8-sig")
        p = ParadoxFileParser()
        bodies.append(p.parse_object(p.tokenize("{" + card_text.replace("$MV$", "movement_labor") + "}"))[0][
            "te_pa_k_lc_mv"][1])
        # Playtest notes U1: the firm branch calls te_pa_ties_row, whose places (te_pa_ties_rank, then te_pa_ties_slot
        # and te_pa_ties_mark, K 1 to 3) write the Political Ties' fields; since 2026-12-09 an organization's
        # te_pa_org_row_copy calls te_pa_ties_rank too (test_an_organizations_row_ranks_its_ties, below)
        politics = (ROOT / "common/scripted_effects/te_pa_politics_effects.txt").read_text(encoding="utf-8-sig")
        p = ParadoxFileParser()
        politics_parsed = p.parse_object(p.tokenize("{" + politics + "}"))[0]
        bodies += [politics_parsed["te_pa_ties_rank"][1]]  # te_pa_ties_row's body sits in te_pa_row_sync
        cls.org_row_copy_calls = {k for k, _ in walk(org_parsed["te_pa_org_row_copy"][1])}
        cls.ties_rank_writes = {dict(items(v))["name"] for k, v in walk(politics_parsed["te_pa_ties_rank"][1])
                                if k == "set_variable"}
        cls.ties_rank_slots = [dict(items(v)) for k, v in walk(politics_parsed["te_pa_ties_rank"][1])
                               if k == "te_pa_ties_slot"]
        for k in (1, 2, 3):
            p = ParadoxFileParser()
            parsed = p.parse_object(p.tokenize("{" + politics.replace("$K$", str(k)) + "}"))[0]
            bodies += [parsed["te_pa_ties_slot"][1], parsed["te_pa_ties_mark"][1]]
        # U3: a holding's ceiling terms, a line a term in its list te_pa_ct_terms_<h>, whose copy and zero modes write
        # te_pa_r_ct_<h>_<t> (te_pa_strength_effects.txt § Ceiling terms); the sync runs them through te_pa_ct_row,
        # an organization's copy and its secret holdings' through te_pa_ct_terms_<h> itself
        strength = (ROOT / "common/scripted_effects/te_pa_strength_effects.txt").read_text(encoding="utf-8-sig")
        for mode in ("copy", "zero"):
            body = re.search(rf"^te_pa_ct_do_{mode} = \{{(.*?)^\}}", strength, re.M | re.S).group(1)
            assert "te_pa_r_ct_$H$_$T$" in body, mode
        terms = {}
        for h, t in re.findall(r"te_pa_ct_do_\$DO\$ = \{ H = (\w+) T = (\w+) \}", strength):
            terms.setdefault(h, []).append(t)
        # (ten: holding requests step 4 added an organization's local's, lc, which no row copies: the page's Locals
        # rows are the state card's kind-9 lines, te_pa_k_lc_mv)
        # (eleven: the late-era holdings' Launch Provider, lch, te_pa_late_effects.txt; twelve: the Security
        # Contractor, sec; thirteen: the Lobbying Office, lob; fourteen: the Data Platform, dat; fifteen: the Offshore
        # Subsidiary, off)
        assert len(terms) == 15, terms
        # the late-era holdings: the sync calls te_pa_late_row, which copies each through te_pa_late_row_one = { H }
        late_text = (ROOT / "common/scripted_effects/te_pa_late_effects.txt").read_text(encoding="utf-8-sig")
        p = ParadoxFileParser()
        late_parsed = p.parse_object(p.tokenize("{" + late_text + "}"))[0]
        late_hs = [dict(items(v))["H"] for k, v in walk(late_parsed["te_pa_late_row"][1]) if k == "te_pa_late_row_one"]
        assert late_hs == ["lch", "sec", "lob", "dat"], late_hs
        # the Offshore Subsidiary's through te_pa_off_row: te_pa_late_row_one once known, its own zeros while secret
        assert "te_pa_off_row" in late_parsed, "te_pa_off_row"
        bodies.append(late_parsed["te_pa_off_row"][1])
        late_hs = late_hs + ["off"]
        for h in late_hs:
            p = ParadoxFileParser()
            bodies.append(p.parse_object(p.tokenize("{" + late_text.replace("$H$", h) + "}"))[0][
                "te_pa_late_row_one"][1])
        # the privileges spec: the sync's two branches call te_pa_gen_pv_row_copy, the grants card's fields
        gen_text = (ROOT / "common/scripted_effects/te_pa_gen_effects.txt").read_text(encoding="utf-8-sig")
        p = ParadoxFileParser()
        gen_parsed = p.parse_object(p.tokenize("{" + gen_text + "}"))[0]
        bodies.append(gen_parsed["te_pa_gen_pv_row_copy"][1])
        # the policy-stance table: called beside te_pa_gen_pv_row_copy, the Policies line's fields
        bodies.append(gen_parsed["te_pa_gen_ps_row_copy"][1])
        # Phase 1's container host: the sync's container branch calls te_pa_ca_row_copy, a container actor's row
        ca_text = (ROOT / "common/scripted_effects/te_pa_ca_effects.txt").read_text(encoding="utf-8-sig")
        p = ParadoxFileParser()
        bodies.append(p.parse_object(p.tokenize("{" + ca_text + "}"))[0]["te_pa_ca_row_copy"][1])
        # the firms' account (the national balance sheet): the sync calls te_pa_bs_row_copy, the account's fields
        brief_text = (ROOT / "common/scripted_effects/te_pa_brief_effects.txt").read_text(encoding="utf-8-sig")
        p = ParadoxFileParser()
        bodies.append(p.parse_object(p.tokenize("{" + brief_text + "}"))[0]["te_pa_bs_row_copy"][1])
        # Phase 2's Regional Blocs: the container branch calls te_rb_ca_row_copy, a bloc's own fields
        rb_text = (ROOT / "common/scripted_effects/te_rb_effects.txt").read_text(encoding="utf-8-sig")
        p = ParadoxFileParser()
        bodies.append(p.parse_object(p.tokenize("{" + rb_text + "}"))[0]["te_rb_ca_row_copy"][1])
        # Phase 3's Criminal Networks: te_crim_ca_row_copy, a network's own fields (te_crim_row_term's TO among them)
        crim_text = (ROOT / "common/scripted_effects/te_crim_effects.txt").read_text(encoding="utf-8-sig")
        p = ParadoxFileParser()
        bodies.append(p.parse_object(p.tokenize("{" + crim_text + "}"))[0]["te_crim_ca_row_copy"][1])
        # the colonial hooks: called beside te_pa_gen_ps_row_copy at the firm's and the organization's syncs, the
        # Colonial Empire line's fields
        ce_text = (ROOT / "common/scripted_effects/te_pa_ce_effects.txt").read_text(encoding="utf-8-sig")
        p = ParadoxFileParser()
        bodies.append(p.parse_object(p.tokenize("{" + ce_text + "}"))[0]["te_pa_ce_row_copy"][1])
        for body in bodies:
            for key, value in walk(body):
                if key in ("te_pa_copy_from", "te_pa_copy_scope", "te_pa_copy_flag", "te_crim_row_term"):
                    cls.written.add(dict(items(value))["TO"])
                elif key == "set_variable":
                    cls.written.add(dict(items(value))["name"])
                elif key == "te_pa_ct_row" or (key.startswith("te_pa_ct_terms_")
                                               and dict(items(value)).get("DO") in ("copy", "zero")):
                    h = dict(items(value))["H"] if key == "te_pa_ct_row" else key[len("te_pa_ct_terms_"):]
                    cls.written |= {f"te_pa_r_ct_{h}_{t}" for t in terms[h]}

    def test_every_row_variable_read_is_written_by_the_sync(self):
        roots = ["common", "events", "gui", "localization/english"]
        reads = {}
        for root in roots:
            for path in (ROOT / root).rglob("*"):
                if path.suffix not in (".txt", ".gui", ".yml") or not path.is_file():
                    continue
                text = path.read_text(encoding="utf-8-sig", errors="replace")
                for m in re.finditer(r"(?:var:|Var\('|GetVariableValue\('|HasVariable\(')(te_pa_r_\w+)", text):
                    reads.setdefault(m.group(1), str(path.relative_to(ROOT)))
        self.assertTrue(reads, "the custom loc reads row variables")
        missing = {name: where for name, where in reads.items() if name not in self.written}
        self.assertEqual(missing, {}, "a row variable the tab reads that te_pa_row_sync never writes")

    def test_an_organizations_row_ranks_its_ties(self):
        # The owner, 2026-12-08: "Movements should probably get a political ties and patronage section to match
        # firms". The movement page's Its Patronage reads the same places as a firm's (te_pa_r_tie_n and each place's
        # group and figures), so the organization's row copy writes them through the firm's ranking.
        self.assertIn("te_pa_ties_rank", self.org_row_copy_calls)
        self.assertEqual(self.ties_rank_writes, {"te_pa_r_tie_n"})
        self.assertEqual(self.ties_rank_slots, [{"K": str(k), "POS": str(k - 1)} for k in (1, 2, 3)])
        gui = (ROOT / "gui/te_pa_movement.gui").read_text(encoding="utf-8-sig")
        page = gui[gui.index("type te_pa_ma_page_ties = flowcontainer {"):]
        page = page[:page.index("\n\t}\n")]
        read = set(re.findall(r"(?:Var\('|GetVariableValue\('|HasVariable\(')(te_pa_r_tie_\w+)", page))
        self.assertEqual(read, {"te_pa_r_tie_n"})
        loc = "\n".join(p.read_text(encoding="utf-8-sig") for p in (ROOT / "localization/english").glob("*.yml"))
        for k in (1, 2, 3):
            with self.subTest(place=k):
                self.assertIn(f'text = "te_pa_ties_pat_{k}"', page)
                self.assertIn(f'tooltip = "te_pa_oties_pat_{k}_tt"', page)
                tip = re.search(rf'^ te_pa_oties_pat_{k}_tt:0 "(.*)"$', loc, re.M).group(1)
                for field in re.findall(r"(te_pa_r_tie_\w+)", tip):
                    self.assertIn(field, self.written)
                self.assertIn(f"te_pa_oties_why_{k}", tip)

    def test_the_sync_copies_the_firm_and_the_figures_task_3_shows(self):
        for name in ("te_pa_r_firm", "te_pa_r_goal", "te_pa_r_reason", "te_pa_r_reason_val", "te_pa_r_reason_good",
                     "te_pa_r_reason_law", "te_pa_r_cond", "te_pa_r_funds", "te_pa_r_conn", "te_pa_r_stand",
                     "te_pa_r_posture", "te_pa_r_share", "te_pa_r_seat", "te_pa_r_stance_enacting",
                     "te_pa_r_cartel", "te_pa_r_reg", "te_pa_r_press", "te_pa_r_town", "te_pa_r_lab",
                     "te_pa_r_found"):
            self.assertIn(name, self.written)
        for goal in GOAL_CODES:
            for kind in ("p", "w", "s"):
                self.assertIn(f"te_pa_r_{kind}_{goal}", self.written)


class TeardownTest(unittest.TestCase):
    """te_pa_teardown removes every static modifier the system applies, country and state alike (none in Task 2;
    each later task's add_modifier is held to a removal here)."""

    def effects(self) -> dict:
        out = {}
        for path in te_pa_files("common/scripted_effects"):
            out.update(parse(str(path.relative_to(ROOT))))
        return out

    def test_every_applied_modifier_is_removed_by_the_teardown(self):
        added = set()
        files = [parse(str(path.relative_to(ROOT))) for path in
                 (*te_pa_files("common/scripted_effects", "common/on_actions", "common/scripted_guis"),
                  *te_pa_files("events"))]
        for tree in files:
            for key, value in walk(tree):
                if key == "add_modifier":
                    name = dict(items(value)).get("name") if isinstance(value, (dict, list)) else value
                    if name:
                        added.add(name)
        effects = self.effects()
        # a name given as a parameter (te_pa_pv_media_apply's $MOD$) stands for each value its callers pass
        for name in sorted(n for n in added if n.startswith("$")):
            added.discard(name)
            param = name.strip("$")
            holders = {e for e, (_op, body) in effects.items()
                       if any(k == "add_modifier" and isinstance(v, (dict, list)) and dict(items(v)).get("name") == name
                              for k, v in walk(body))}
            passed = {dict(items(v)).get(param) for tree in files for k, v in walk(tree)
                      if k in holders and isinstance(v, (dict, list))}
            passed.discard(None)
            self.assertTrue(passed, f"{name}: no caller of {sorted(holders)} passes {param}")
            added |= passed
        removed, seen = set(), set()

        def visit(name):
            if name in seen or name not in effects:
                return
            seen.add(name)
            for key, value in walk(effects[name][1]):
                if key == "remove_modifier":
                    removed.add(value)
                elif key == "remove_modifier_if_exists_effect" and isinstance(value, (dict, list)):
                    # the guarded removal (extra_effects.txt): a modifier the scope lacks logs a line a bare call
                    removed.add(dict(items(value)).get("MODIFIER"))
                elif key in effects:
                    visit(key)

        visit("te_pa_teardown")
        self.assertEqual(added - removed, set(), "a modifier the system applies that the teardown leaves")

    def test_the_teardown_leaves_the_records(self):
        removed = {v for k, v in walk(self.effects()["te_pa_teardown"][1]) if k == "remove_variable"}
        self.assertFalse(removed & {"te_pa_init", "te_pa_goal", "te_pa_funds", "te_pa_conn", "te_pa_stand",
                                    "te_pa_posture", "te_pa_turn_in"})
        self.assertIn("te_pa_q_in", removed)  # the marker the monthly pulse's latch reads


class LedgerTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.custom = parse(CUSTOM_LOC)
        cls.loc = {}
        for path in (ROOT / "localization" / "english").glob("*.yml"):
            for line in path.read_text(encoding="utf-8-sig").splitlines():
                m = re.match(r"\s*([\w.]+):\d*\s", line)
                if m:
                    cls.loc[m.group(1)] = line

    def lines(self, key: str, var: str) -> dict[str, str]:
        out = {}
        for k, value in items(self.custom[key][1]):
            if k != "text":
                continue
            body = dict(items(value))
            trigger = dict(items(body["trigger"])) if "trigger" in body else {}
            out[trigger.get(f"var:{var}", "fallback")] = body["localization_key"]
        return out

    def test_every_verb_used_has_a_line(self):
        verbs = set()
        for path in (*te_pa_files("common/scripted_effects", "common/scripted_guis", "common/on_actions"),
                     *te_pa_files("events")):
            text = path.read_text(encoding="utf-8-sig")
            verbs.update(int(v) for v in re.findall(r"\bVERB = (\d+)", text))
        self.assertTrue(verbs)
        lines = self.lines("te_pa_ledger_line", "te_pa_l_verb")
        for verb in sorted(verbs):
            with self.subTest(verb=verb):
                # plan § Storage: codes run 1-159; the second pass's Concessions track adds 160-179; the third pass's
                # laws track 180-199 (the campaign for a law, te_pa_campaign_effects.txt), its Favor 200-229; the
                # rivals' pressure 230-244 (issue #2160, te_pa_rivals_effects.txt); pa4's Favor requests (Invest Here,
                # Keep the Peace) 245-254; a law that forbids monopolies 255-257 (issue #2202, te_pa_trust_effects.txt);
                # Directed Privatization and Build Works 258-279 (2026-12-14, te_pa_pz_effects.txt); the late-era
                # holdings 280-300 (2026-12-19, te_pa_late_effects.txt: 280-296 used);
                # a movement actor's own lines 301-479 (the chassis design § 7.6: its goals from 301, the chassis's
                # 340-359; the organizations' 360-479, the organizations design § 21.20: te_pa_org_effects.txt); the
                # privileges spec's 480-699 (a firm's grants and an organization's, te_pa_pv_effects.txt; 559 until
                # the eight-a-side grants of 2026-12-08); a container actor's 700-999 (Phase 1's container host,
                # te_pa_ca_effects.txt: its own 700-719, then Phase 2's and Phase 3's types)
                self.assertTrue(verb <= 300 or 301 <= verb <= 999, f"codes run 1-300 and 301-999, not {verb}")
                self.assertIn(str(verb), lines)
                self.assertIn(lines[str(verb)], self.loc)
        self.assertIn(lines["fallback"], self.loc)

    def test_task_2s_codes_sit_in_its_block(self):
        for path in (ROOT / GOALS, ROOT / LEDGER):
            for verb in re.findall(r"\bVERB = (\d+)", path.read_text(encoding="utf-8-sig")):
                self.assertTrue(1 <= int(verb) <= 19, verb)

    def test_every_reason_code_has_a_line(self):
        codes = set(re.findall(r"name = te_pa_reason value = (\d+)", (ROOT / GOALS).read_text(encoding="utf-8-sig")))
        codes.discard("0")
        self.assertGreater(len(codes), 15)
        lines = self.lines("te_pa_reason_text", "te_pa_r_reason")
        for code in sorted(codes):
            with self.subTest(code=code):
                self.assertIn(code, lines)
                self.assertIn(lines[code], self.loc)

    def test_names_have_lines(self):
        for key, var in (("te_pa_goal_name", "te_pa_r_goal"), ("te_pa_cond_name", "te_pa_r_cond"),
                         ("te_pa_posture_name", "te_pa_r_posture")):
            for loc in self.lines(key, var).values():
                self.assertIn(loc, self.loc)

    def test_eviction_at_20(self):
        text = (ROOT / LEDGER).read_text(encoding="utf-8-sig")
        self.assertIn("any_in_list = { variable = te_pa_ledger count >= 21 has_tag = te_pa_ledger }", text)
        self.assertIn("order_by = te_pa_ledger_age_order", text)
        values = (ROOT / "common/script_values/te_pa_ledger_values.txt").read_text(encoding="utf-8-sig")
        self.assertIn("subtract = te_pa_ledger_recency_order", values)  # oldest first at position 0



def block(rel: str, name: str) -> str:
    """A top-level entity's text, from its `name = {` line to its closing brace."""
    text = (ROOT / rel).read_text(encoding="utf-8-sig")
    m = re.search(rf"^{re.escape(name)} = \{{\n.*?^\}}", text, re.S | re.M)
    if not m:
        raise AssertionError(f"{name} not in {rel}")
    return m.group(0)


class RemovalTest(unittest.TestCase):
    """Review A's 2: whether remove_company fires on_company_disbanded is unread, so the mod clears a firm before each
    of its own removals, and the on-action's guard then skips a second clear."""

    def test_every_remove_company_of_the_mods_clears_the_firm_first(self):
        found = 0
        for folder in ("common", "events"):
            for path in sorted((ROOT / folder).rglob("*.txt")):
                text = path.read_text(encoding="utf-8-sig")
                for m in re.finditer(r"remove_company = (\S+)", text):
                    if "company_gm_name_carrier" in m.group(1):
                        continue  # the Grand Monument naming placeholder: never a firm (te_pa_gen_excluded_type)
                    found += 1
                    before = text[max(0, m.start() - 400):m.start()]
                    with self.subTest(file=path.name, at=m.start()):
                        self.assertIn("te_pa_clear_before_removal = yes", before)
        self.assertGreaterEqual(found, 3)

    def test_the_clear_before_removal_saves_the_home_and_guards_the_record(self):
        clear = block(CORE, "te_pa_clear_before_removal")
        self.assertIn("has_variable = te_pa_init", clear)
        self.assertLess(clear.index("save_scope_as = te_pa_home"), clear.index("te_pa_clear_firm = yes"))
        self.assertNotRegex(clear, r"\broot\b|\bROOT\b")  # an article's on_entry_into_force has the article as ROOT
        # The clear removes the marker the on-action's guard reads, so a second clear is skipped.
        self.assertIn("remove_variable = te_pa_init", block(CORE, "te_pa_clear_firm"))
        self.assertIn("limit = { has_variable = te_pa_init }",
                      block("common/on_actions/te_pa_on_actions.txt", "te_pa_company_disbanded"))


class VersionTest(unittest.TestCase):
    """Review A's 4 and C's 7: numbers the generator gives by position are re-derived or lapse after a mod update."""


    def test_an_incompatible_version_lapses_what_names_a_law_before_the_fresh_pick(self):
        """#2217: te_pa_camp_law was never lapsed, so a campaign named whatever law took its old number, and the
        fresh law pick read the ask's and the pledge's stale laws before they were cleared. All three go first."""
        check = block(CORE, "te_pa_gen_ver_check")
        stale = check[check.index("te_pa_gen_ver_stale = { VAR = te_pa_gen_ver }"):]
        firms = stale[stale.index("every_company = {"):]
        fresh = firms.index("te_pa_gen_ver_firm = yes")
        for call in ("te_pa_move_ask_clear = yes", "te_pa_pledge_drop = yes", "te_pa_camp_drop = yes"):
            self.assertLess(firms.index(call), fresh, call)
        self.assertRegex(firms[:fresh], r"if = \{\s*limit = \{ has_variable = te_pa_camp_law \}\s*te_pa_camp_drop = yes")
        self.assertIn("te_pa_drop = { VAR = te_pa_camp_law }",
                      block("common/scripted_effects/te_pa_campaign_effects.txt", "te_pa_camp_drop"))
        # the compatible branch still lapses nothing
        self.assertNotIn("te_pa_camp_drop", check[:check.index("te_pa_gen_ver_stale = { VAR = te_pa_gen_ver }")])

    def test_the_country_check_runs_before_the_turns(self):
        monthly = block(CORE, "te_pa_monthly")
        self.assertLess(monthly.index("te_pa_gen_ver_check = yes"), monthly.index("te_pa_turn = yes"))
        self.assertLess(monthly.index("save_scope_as = te_pa_home"), monthly.index("te_pa_gen_ver_check = yes"))
        check = block(CORE, "te_pa_gen_ver_check")
        self.assertIn("te_pa_gen_ver_stale = { VAR = te_pa_gen_ver }", check)
        self.assertIn("set_variable = { name = te_pa_gen_ver value = te_pa_gen_version }", check)
        self.assertIn("te_pa_gen_ver_firm = yes", check)
        self.assertIn("te_pa_move_lapse = { VERB = 19 }", check)
        for name in ("te_pa_move_ask_clear", "te_pa_pledge_drop", "te_pa_pt_close"):
            self.assertIn(f"{name} = yes", check)
        for var in ("te_pa_stake_law", "te_pa_rs_tech", "te_pa_sp_tech", "te_pa_reason_good", "te_pa_reason_law",
                    "te_pa_l_good", "te_pa_l_law", "te_pa_l_tech"):
            self.assertIn(f"te_pa_gen_ver_zero = {{ VAR = {var} }}", check)
        for var in ("te_pa_stall_law", "te_pa_speed_law"):
            self.assertIn(f"te_pa_drop = {{ VAR = {var} }}", check)
        # Favor's marks by number (P2 of the play-test notes of 2026-12-03, its review): the wants, the requests' marks
        # on the enactment, the stance stamps (stamped again by the new number) and the tariff slots
        for var in ("te_pa_fv_tw", "te_pa_fv_wl_law", "te_pa_fv_wl_pts", "te_pa_fv_wl_g", "te_pa_fv_down_law",
                    "te_pa_fv_back_law", "te_pa_fv_lst", "te_pa_fv_lst_law"):
            self.assertIn(f"te_pa_drop = {{ VAR = {var} }}", check)
        for slot in ("out", "in1", "in2"):
            self.assertIn(f"te_pa_fv_tariff_clear = {{ S = {slot} }}", check)
        # each law group's month it last earned (te_pa_fv_lg_<n>, numbered in the law table's order; P3's lapse): a
        # renumbering lets a firm earn a group's law again within its ten years, once
        self.assertIn("te_pa_gen_fv_lg_clear = yes", check)
        self.assertLess(check.index("set_variable = { name = te_pa_side_law value = te_pa_gen_enacting_law_index }"),
                        check.index("te_pa_fv_sides_open = yes"))
        self.assertIn("te_pa_gen_assess = yes", block(CORE, "te_pa_gen_ver_firm"))

    def test_the_state_check_runs_first_and_reaches_every_family(self):
        trust = "common/scripted_effects/te_pa_trust_effects.txt"
        pulse = block(trust, "te_pa_state_monthly")
        self.assertLess(pulse.index("te_pa_gen_ver_state = yes"), pulse.index("set_variable = { name = te_pa_st_lift_on value = 0 }"))
        self.assertLess(pulse.index("te_pa_gen_ver_state = yes"), pulse.index("te_pa_gen_found_apply = yes"))
        state = block(trust, "te_pa_gen_ver_state")
        self.assertIn("te_pa_gen_ver_stale = { VAR = te_pa_st_gen_ver }", state)
        for family in ("found", "town", "lift", "cn", "post"):
            self.assertIn(f"te_pa_gen_{family}_remove_all = yes", state)
        for var in ("te_pa_st_found_type", "te_pa_st_town_type", "te_pa_st_lift_type", "te_pa_c1_type",
                    "te_pa_c2_type", "te_pa_st_post_type"):
            self.assertIn(f"has_variable = {var}", state)
        # Every state family that stores a firm type's number is one the check names.
        stored = set()
        for path in te_pa_files("common/scripted_effects"):
            stored.update(re.findall(r"name = (te_pa_(?:st_\w+|c\$N\$)_type) value = scope:\w+\.var:te_pa_g_type",
                                     path.read_text(encoding="utf-8-sig")))
        # pa4's Invest Here stages its firm's type on the state for the generated pull and removes it in the same
        # effect (te_pa_fv_inv_state_monthly, the firm's own version checked first): nothing stored to check
        stored.discard("te_pa_st_ih_type")
        walk = block("common/scripted_effects/te_pa_favor_effects.txt", "te_pa_fv_inv_state_monthly")
        self.assertRegex(walk, r"te_pa_gen_ver_firm = yes[\s\S]*name = te_pa_st_ih_type value = scope:te_pa_ih_firm"
                               r"\.var:te_pa_g_type \}\s*te_pa_gen_cn_pull_add = \{ T = te_pa_st_ih_type V = "
                               r"te_pa_fv_inv_pull_value \}\s*remove_variable = te_pa_st_ih_type")
        self.assertEqual(stored, {"te_pa_st_found_type", "te_pa_st_town_type", "te_pa_st_lift_type",
                                  "te_pa_c$N$_type"})

    def test_a_compatible_version_is_only_restamped(self):
        """A version the present numbering strictly extends (the generated te_pa_gen_ver_compatible: laws appended,
        no number moved; a reviewer's finding, 2026-11-29) re-stamps the country and assesses its firms afresh, with
        none of the lapses, drops or blanking; a state is only re-stamped; any other stored version, or none, still
        gets the full treatment."""
        check = block(CORE, "te_pa_gen_ver_check")
        compatible, _, rest = check.partition("\n\telse_if = {")
        self.assertRegex(compatible, r"\n\tif = \{\s*limit = \{ te_pa_gen_ver_compatible = \{ VAR = te_pa_gen_ver \} \}")
        self.assertIn("set_variable = { name = te_pa_gen_ver value = te_pa_gen_version }", compatible)
        self.assertRegex(compatible, r"every_company = \{\s*limit = \{ has_variable = te_pa_init \}\s*"
                                     r"te_pa_gen_ver_firm = yes\s*\}")
        lapses = ("te_pa_move_lapse", "te_pa_pt_close", "te_pa_move_ask_clear", "te_pa_pledge_drop",
                  "te_pa_gen_ver_zero", "te_pa_drop", "te_pa_sides_clear", "te_pa_row_sync")
        for name in lapses:
            self.assertNotIn(name, compatible, name)
            self.assertIn(name, rest, name)
        self.assertRegex(rest, r"^\s*limit = \{ te_pa_gen_ver_stale = \{ VAR = te_pa_gen_ver \} \}")
        state = block("common/scripted_effects/te_pa_trust_effects.txt", "te_pa_gen_ver_state")
        compatible, _, rest = state.partition("\n\telse_if = {")
        self.assertEqual([line.strip() for line in compatible.strip().splitlines()[1:]], [
            "if = {", "limit = { te_pa_gen_ver_compatible = { VAR = te_pa_st_gen_ver } }",
            "set_variable = { name = te_pa_st_gen_ver value = te_pa_gen_version }", "}"])
        self.assertIn("te_pa_gen_ver_stale = { VAR = te_pa_st_gen_ver }", rest)
        self.assertIn("te_pa_gen_found_remove_all = yes", rest)
        # the lift's writer takes no compatible mark for an old number
        self.assertIn("NOT = { te_pa_gen_ver_compatible = { VAR = $VAR$ } }",
                      block("common/scripted_triggers/te_pa_core_triggers.txt", "te_pa_gen_ver_old"))

        # The branches as the script takes them, for a stored version read from the generated trigger.
        generated = block("common/scripted_triggers/te_pa_gen_triggers.txt", "te_pa_gen_ver_compatible")
        listed = {int(v) for v in re.findall(r"var:\$VAR\$ \?= (\d+)", generated)}
        current = int(re.search(r"(?m)^te_pa_gen_version = (\d+)",
                                (ROOT / "common/script_values/te_pa_gen_values.txt").read_text(encoding="utf-8-sig"))
                      .group(1))

        def branch(stored):
            if stored is not None and stored in listed:
                return "re-stamped"
            if stored is None or stored != current:
                return "full"
            return "none"

        self.assertEqual(branch(77877), "re-stamped")
        self.assertEqual(branch(12345), "full", "an unknown version still lapses what it names")
        self.assertEqual(branch(None), "full")
        self.assertEqual(branch(current), "none")

    def test_the_lift_takes_an_old_number_for_its_own(self):
        relief = "common/scripted_effects/te_pa_relief_effects.txt"
        self.assertIn("te_pa_gen_ver_old = { VAR = te_pa_st_gen_ver }", block(relief, "te_pa_relief_lift_write"))
        off = block(relief, "te_pa_relief_lift_off")
        self.assertIn("te_pa_gen_ver_old = { VAR = te_pa_st_gen_ver }", off)
        self.assertIn("te_pa_gen_lift_remove_all = yes", off)

    def test_the_cache_latch_holds_the_version(self):
        self.assertIn("te_pa_gen_ver_stale_global = { VAR = te_pa_tech_cached }", block(CORE, "te_pa_monthly"))
        on_actions = (ROOT / "common/on_actions/te_pa_on_actions.txt").read_text(encoding="utf-8-sig")
        self.assertIn("set_global_variable = { name = te_pa_tech_cached value = te_pa_gen_version }", on_actions)


class FavoredRivalTest(unittest.TestCase):
    """Review A's 6, spec § 4.7: while a firm is Favored, the other firms of its country in its sector lose ground; the
    privileges spec (§ 4.7) made the loss Connections, the officials' attention, rather than Standing."""

    def test_a_favored_rival_costs_connections_each_quarter(self):
        values = parse(CORE_VALUES)
        self.assertEqual(number(values, "te_pa_favored_rival_conn"), 2)
        accrue = block(CORE, "te_pa_accrue")
        self.assertLess(accrue.index("name = te_pa_stand value = te_pa_stand_after_quarter"),
                        accrue.index("te_pa_favored_rival_quarter = yes"))
        rival = block(CORE, "te_pa_favored_rival_quarter")
        for needed in ("NOT = { this = scope:te_pa_fr_firm }", "var:te_pa_posture ?= 1", "te_pa_v_g_main > 0",
                       "te_pa_v_g_main >= te_pa_fr_g_main", "te_pa_v_g_main <= te_pa_fr_g_main",
                       "te_pa_conn_set = { TO = te_pa_conn_after_favored_rival WHY = ev }"):
            self.assertIn(needed, rival)
        self.assertNotIn("te_pa_stand_set", rival)
        # The loss, held at 0 or more (through te_pa_conn_set, so the year's tally sees it).
        after = block(CORE_VALUES, "te_pa_conn_after_favored_rival")
        for needed in ("subtract = te_pa_favored_rival_conn", "min = 0", "max = 100"):
            self.assertIn(needed, after)

    def test_the_posture_says_so(self):
        loc = "".join(p.read_text(encoding="utf-8-sig") for p in (ROOT / "localization/english").glob("*.yml"))
        favored = re.search(r"^ te_pa_posture_favored_does_tt:0 \"(.*)\"$", loc, re.M).group(1)
        self.assertIn("lose 2 Connections a quarter", favored)
        self.assertIn("te_pa_favored_rival_conn", re.search(r"^ te_pa_how_posture:0 (.*)$", loc, re.M).group(1))

    def test_the_posture_buttons_figures_are_the_rules(self):
        """The posture buttons' hovers write their figures (a scripted GUI's custom_tooltip, and a row's custom loc), so
        each is held to its value here; U5 of the play-test notes of 2026-12-03 gave them as figures ("50% faster",
        "20 lower") where they had been relations ("half again", "as much lower")."""
        loc = "".join(p.read_text(encoding="utf-8-sig") for p in (ROOT / "localization/english").glob("*.yml"))
        favored = re.search(r"^ te_pa_posture_favored_does_tt:0 \"(.*)\"$", loc, re.M).group(1)
        restrained = re.search(r"^ te_pa_posture_restrained_does_tt:0 \"(.*)\"$", loc, re.M).group(1)
        core = (ROOT / CORE_VALUES).read_text(encoding="utf-8-sig")
        strength = (ROOT / "common/script_values/te_pa_strength_values.txt").read_text(encoding="utf-8-sig")
        fast = float(re.search(r"(?m)^te_pa_conn_favored_mult = ([\d.]+)", core).group(1))
        slow = float(re.search(r"(?m)^te_pa_conn_restrained_mult = ([\d.]+)", core).group(1))
        ceiling = int(re.search(r"(?m)^te_pa_ceiling_posture = (\d+)", strength).group(1))
        self.assertIn(f"the firm's Connections grow {round((fast - 1) * 100)}% faster", favored)
        self.assertEqual(slow, 0.5)
        self.assertIn("the firm's Connections grow at half the pace", restrained)
        self.assertIn(f"every holding except its cartel is {ceiling} higher", favored)
        self.assertIn(f"every holding, its cartel's included, is {ceiling} lower", restrained)
        # the cartel's line, and a Restrained firm's above it (the owner, 2026-12-19)
        trust = (ROOT / "common/script_values/te_pa_trust_values.txt").read_text(encoding="utf-8-sig")
        share = float(re.search(r"(?m)^te_pa_cartel_share = ([\d.]+)", trust).group(1))
        add = float(re.search(r"(?m)^te_pa_cartel_restrained_add = ([\d.]+)", trust).group(1))
        self.assertIn(f"only at Market Power {round((share + add) * 100)}, not {round(share * 100)}", restrained)


class OrderByTest(unittest.TestCase):
    """An ordered iterator's order_by names a value the engine can read.

    The engine reads an unknown name as an event target link, logs it to error.log and orders the list by nothing, so
    position = 0 picks an arbitrary element: te_pa_cm_pick_gov's te_pa_party_gov_clout was undefined from the first
    version until the second pass's smoke run (2026-11-28).
    """

    SCRIPT_DIRS = ("common/scripted_effects", "common/scripted_triggers", "common/script_values",
                   "common/scripted_guis", "events")

    def test_every_order_by_names_a_defined_value(self):
        defined = set()
        for path in (ROOT / "common/script_values").glob("*.txt"):
            defined |= set(re.findall(r"^([A-Za-z0-9_.\-]+)\s*=", path.read_text(encoding="utf-8-sig"), re.M))
        defined |= set(json.loads((ROOT / "vanilla_parsed/common/script_values.json").read_text(encoding="utf-8")))
        engine = set()
        for line in (ROOT / "docs/engine/triggers_summary.txt").read_text(encoding="utf-8").splitlines():
            parts = line.split("|")
            if len(parts) >= 3 and not line.startswith("#"):
                engine.add(parts[1])
        self.assertIn("ig_clout", engine)
        seen, unknown = 0, []
        for path in te_pa_files(*self.SCRIPT_DIRS, generated=True):
            for match in re.finditer(r"\border_by\s*=\s*([^\s{}]+)", path.read_text(encoding="utf-8-sig")):
                seen += 1
                # a name built from a parameter: every name a call builds must be defined (foreign backing's K, fb or
                # ub, te_pa_fb_effects.txt)
                names = [match.group(1).replace("$K$", k) for k in ("fb", "ub")] if "$K$" in match.group(1) \
                    else [match.group(1)]
                # or one a caller passes as ORDER (the Markets page's sort, te_pa_mk_effects.txt)
                if match.group(1) == "$ORDER$":
                    names = re.findall(r"\bORDER = (\w+)", path.read_text(encoding="utf-8-sig"))
                    self.assertTrue(names, path.name)
                if any(name not in defined | engine for name in names):
                    unknown.append(f"{path.name}: {match.group(1)}")
        self.assertGreater(seen, 100)
        self.assertEqual(unknown, [], "order_by names no script value or engine trigger")

    def test_the_governments_party_is_ordered_by_its_governing_members_clout(self):
        values = parse("common/script_values/te_pa_politics_values.txt")
        body = repr(values["te_pa_party_gov_clout"][1])
        self.assertIn("every_member", body)
        self.assertIn("is_in_government", body)
        self.assertIn("ig_clout", body)
        self.assertIn("order_by = te_pa_party_gov_clout",
                      block("common/scripted_effects/te_pa_politics_effects.txt", "te_pa_cm_pick_gov"))


class FirstTurnSpreadTest(unittest.TestCase):
    """A new firm's first turn falls in each of the twelve months as often as in any other, so the world's turns
    spread over the year. A random_list's key is its entry's weight: with the keys 1 to 12 the twelfth month was
    drawn twelve times as often as the first (found 2026-11-29)."""

    def test_each_month_is_as_likely_as_another(self):
        record = parse(CORE)["te_pa_make_record"][1]
        lists = [v for k, v in items(record) if k == "random_list"]
        self.assertEqual(len(lists), 1)
        branches = list(items(lists[0]))
        self.assertEqual({w for w, _ in branches}, {"1"}, "every month weighs the same (a random_list's keys are weights)")
        months = []
        for _w, body in branches:
            sets = [dict(items(v)) for k, v in items(body) if k == "set_variable"]
            self.assertEqual([s["name"] for s in sets], ["te_pa_turn_in"])
            months.append(int(float(sets[0]["value"])))
        self.assertEqual(months, list(range(1, 13)))


class GrievanceFadeTest(unittest.TestCase):
    """The owner, 2026-11-29: "I might say X%/year, so if you accumulate a ton of grievance, it isn't stuck at high
    boldness for many decades - a generation or two should be enough to wipe the slate clean, more or less." Each year
    at its turn, before anything that turn reads it, a firm's Grievance loses te_pa_griev_fade of itself (5%, the
    coordinator's first guess for the X); a remainder under te_pa_griev_floor becomes 0. Grievance is a fraction."""

    READ = re.compile(r"(var:te_pa_griev|te_pa_v_griev|var:te_pa_r_griev)\s*(\?=|<=|>=|<|>|=)\s*([\w.:-]+)")
    # The only comparisons a fraction cannot break: set or not, and under the floor.
    ALLOWED = {(">", "0"), ("=", "0"), ("?=", "0"), ("<", "te_pa_griev_floor")}

    @classmethod
    def setUpClass(cls):
        cls.values = parse(CORE_VALUES)
        cls.values_text = (ROOT / CORE_VALUES).read_text(encoding="utf-8-sig")
        # the texts, and the concepts' (Grievance's own, concept_te_pa_grievance_desc)
        cls.loc = "".join((ROOT / f"localization/english/te_{name}_l_english.yml").read_text(encoding="utf-8-sig")
                          for name in ("miscellaneous", "concepts"))

    def loc_line(self, key):
        m = re.search(rf'^ {key}:0 "(.*)"', self.loc, re.M)
        self.assertIsNotNone(m, key)
        return m.group(1)

    def test_the_fade_is_a_named_first_guess_with_the_owners_words(self):
        self.assertEqual(number(self.values, "te_pa_griev_fade"), 0.05)
        self.assertEqual(number(self.values, "te_pa_griev_floor"), 0.05)
        above = self.values_text[:self.values_text.index("\nte_pa_griev_fade = ")][-900:]
        self.assertIn("wipe the slate clean", above)
        self.assertIn("A first guess, the\n# coordinator's", above)
        keep = list(items(self.values["te_pa_griev_keep"][1]))
        self.assertEqual(keep, [("value", "1"), ("subtract", "te_pa_griev_fade")])

    def test_the_fade_is_the_turns_first_step_and_runs_nowhere_else(self):
        turn = block(CORE, "te_pa_turn")
        steps = [line.strip() for line in turn.splitlines()[1:-1] if line.strip() and not line.strip().startswith("#")]
        self.assertEqual(steps[:2], ["save_scope_as = te_pa_firm", "te_pa_griev_fade_year = yes"])
        callers = []
        for path in te_pa_files("common/scripted_effects", "events", "common/on_actions", generated=True):
            text = path.read_text(encoding="utf-8-sig")
            callers += [path.name for _ in re.finditer(r"\bte_pa_griev_fade_year = yes", text)]
        # The chassis S2: a movement actor's turn (te_pa_ma_turn, te_pa_ma_effects.txt) is its other caller, also first;
        # Phase 1's container host: a container actor's turn (te_pa_ca_turn, te_pa_ca_effects.txt) the third.
        self.assertEqual(callers, ["te_pa_ca_effects.txt", "te_pa_core_effects.txt", "te_pa_ma_effects.txt"],
                         "once a year: the turns, a firm's, a movement actor's and a container actor's, are its callers")
        ca_turn = block("common/scripted_effects/te_pa_ca_effects.txt", "te_pa_ca_turn")
        ca_steps = [ln.strip() for ln in ca_turn.splitlines()[1:-1] if ln.strip() and not ln.strip().startswith("#")]
        self.assertEqual(ca_steps[:2], ["save_scope_as = te_pa_firm", "te_pa_griev_fade_year = yes"])
        ma_turn = block("common/scripted_effects/te_pa_ma_effects.txt", "te_pa_ma_turn")
        ma_steps = [ln.strip() for ln in ma_turn.splitlines()[1:-1] if ln.strip() and not ln.strip().startswith("#")]
        self.assertEqual(ma_steps[:2], ["save_scope_as = te_pa_firm", "te_pa_griev_fade_year = yes"])
        # te_pa_turn itself has one caller, the monthly countdown that runs it every te_pa_turn_months, and so has
        # te_pa_ma_turn, the same countdown's movement walk
        core = (ROOT / CORE).read_text(encoding="utf-8-sig")
        self.assertEqual(len(re.findall(r"\bte_pa_turn = yes", core)), 1)
        self.assertEqual(len(re.findall(r"\bte_pa_ma_turn = yes", core)), 1)
        fade = block(CORE, "te_pa_griev_fade_year")
        self.assertIn("change_variable = { name = te_pa_griev multiply = te_pa_griev_keep }", fade)
        self.assertLess(fade.index("multiply = te_pa_griev_keep"), fade.index("te_pa_griev_tidy = yes"))

    def test_ten_points_fade_as_the_owner_asked(self):
        fade, floor = number(self.values, "te_pa_griev_fade"), number(self.values, "te_pa_griev_floor")

        def after(points, years):
            for _ in range(years):
                points *= 1 - fade
                if points < floor:
                    points = 0.0
            return points

        self.assertAlmostEqual(after(10, 10), 6, delta=0.1)
        self.assertLess(after(10, 46), 1)
        self.assertGreater(after(10, 27), 2, "a generation leaves about a quarter")
        self.assertLess(after(10, 27), 3)
        self.assertEqual(after(1, 60), 0, "a point's remainder goes to 0 within two generations")

    def test_the_remainder_under_the_floor_becomes_0(self):
        tidy = block(CORE, "te_pa_griev_tidy")
        self.assertIn("var:te_pa_griev < te_pa_griev_floor", tidy)
        self.assertIn("set_variable = { name = te_pa_griev value = 0 }", tidy)

    def test_a_rescue_never_takes_grievance_below_0(self):
        rescue = block("common/scripted_effects/te_pa_relief_effects.txt", "te_pa_answer_relief_grant")
        at = rescue.index("change_variable = { name = te_pa_griev add = -1 }")
        self.assertIn("te_pa_griev_tidy = yes", rescue[at:at + 200])
        self.assertIn("limit = { te_pa_v_griev > 0 }", rescue[:at])
        self.assertEqual(self.loc_line("te_pa_relief_griev_tt"), "Its Grievance falls by #v 1#!, or to none if it has less.")

    def test_nothing_compares_grievance_in_a_way_a_fraction_breaks(self):
        found = []
        for d in ("common/scripted_effects", "common/script_values", "common/scripted_triggers", "events",
                  "common/scripted_guis", "common/customizable_localization"):
            for path in te_pa_files(d, generated=True):
                for line in path.read_text(encoding="utf-8-sig").splitlines():
                    code = line.split("#", 1)[0]
                    for m in self.READ.finditer(code):
                        found.append((path.name, m.group(2), m.group(3)))
        self.assertTrue(found)
        for name, op, right in found:
            with self.subTest(file=name, compare=f"{op} {right}"):
                self.assertIn((op, right), self.ALLOWED)
        gui = "\n".join(path.read_text(encoding="utf-8-sig") for path in sorted((ROOT / "gui").glob("te_pa*.gui")))
        self.assertNotIn("te_pa_r_griev", gui, "the page prints it through its loc line, which tests 0 alone")
        self.assertIn("EqualTo_CFixedPoint( ScriptContainer.GetVariableValue('te_pa_r_griev'), '(CFixedPoint)0' )",
                      self.loc_line("te_pa_det_griev"))

    def test_the_page_prints_one_decimal_and_none_at_0(self):
        self.assertEqual(self.loc_line("te_pa_det_griev_n"), "#v [ScriptContainer.GetVariableValue('te_pa_r_griev')|1]#!")
        self.assertEqual(self.loc_line("te_pa_det_griev_none"), "None")
        self.assertIn("'te_pa_det_griev_none', 'te_pa_det_griev_n'", self.loc_line("te_pa_det_griev"))

    def test_the_hovers_read_the_named_value_and_none_says_it_is_permanent(self):
        for key, scope in (("te_pa_move_griev_tt", "GetPlayer"), ("te_pa_how_moves", "GetPlayer"),
                           ("concept_te_pa_grievance_desc", "GetPlayer"), ("te_pa_aw_bd_griev_tt", "ScriptContainer")):
            with self.subTest(key=key):
                self.assertIn(f"[{scope}.MakeScope.ScriptValue('te_pa_griev_fade')|%0]", self.loc_line(key))
        self.assertTrue(self.loc_line("te_pa_move_griev_tt").endswith("of itself a year, and a rescue clears a point."))
        for line in self.loc.splitlines():
            if "Grievance" in line:
                self.assertNotIn("not fade", line)


if __name__ == "__main__":
    unittest.main()
