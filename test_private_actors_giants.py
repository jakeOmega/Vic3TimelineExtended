"""Private Actors, giant firms (P4 of the play-test notes of 2026-12-04, "Giant firms hold too few holdings"; decision
P-d's first two steps; docs/systems/mod_systems/private_actors.md § Size).

What is pinned here:

- a firm's size is its headquarters' profit (the main one's weekly_profit and each regional one's, times 52) over the
  world factor, smoothed a third of the way a reading, read at the turn where the turn found its headquarters;
- the concession cap is 500 times that profit's share of the world's GDP, rounded up, at least 1: at the owner's
  examples (2026-12-04) the East India Company gets 2 in 1836, every other 1836 firm 1, and SAP in the owner's 2020
  game about 30;
- a firm over a cap that fell keeps what it holds: the cap is read only as "fewer than" before an opening;
- a large firm diversifies only when every holding it pays for in Funds is full, one new kind at home a turn in a fixed
  order and a concession under its cap, at each verb's own price; no player or AI test;
- the self-check firm_size logs its verdict once and has its play-test row.

Run: .venv/bin/python -m pytest test_private_actors_giants.py -q
"""

import math
import re
import unittest
from pathlib import Path

from paradox_file_parser import ParadoxFileParser

ROOT = Path(__file__).resolve().parent
CORE_VALUES = "common/script_values/te_pa_core_values.txt"
ABROAD_VALUES = "common/script_values/te_pa_abroad_values.txt"
TRUST_VALUES = "common/script_values/te_pa_trust_values.txt"
DEBUG_VALUES = "common/script_values/te_pa_debug_values.txt"
GM_VALUES = "common/script_values/gm_values.txt"
CORE_EFFECTS = "common/scripted_effects/te_pa_core_effects.txt"
TRUST_EFFECTS = "common/scripted_effects/te_pa_trust_effects.txt"
DEBUG_EFFECTS = "common/scripted_effects/te_pa_debug_effects.txt"
TRUST_TRIGGERS = "common/scripted_triggers/te_pa_trust_triggers.txt"
ABROAD_TRIGGERS = "common/scripted_triggers/te_pa_abroad_triggers.txt"
PLAYTEST = "docs/testing/private-actors-playtest.md"

WORLD_GDP_1836 = 404_100_000


def text(rel) -> str:
    return (ROOT / rel).read_text(encoding="utf-8-sig")


def parse(rel) -> dict:
    p = ParadoxFileParser()
    return p.parse_object(p.tokenize("{" + text(rel) + "}"))[0]


def items(node):
    for part in node if isinstance(node, list) else [node]:
        if isinstance(part, dict):
            for key, (_op, value) in part.items():
                yield key, value


def block(source: str, name: str) -> str:
    """The body of the top-level `name = { … }` block."""
    m = re.search(rf"^{re.escape(name)} = \{{", source, re.M)
    if not m:
        raise AssertionError(f"no {name} block")
    depth, i = 0, m.end() - 1
    while True:
        depth += {"{": 1, "}": -1}.get(source[i], 0)
        if depth == 0:
            return source[m.end():i]
        i += 1


def evaluate(node, env: dict, values: dict, cond=lambda limit: False, start: float = 0.0) -> float:
    """A script value's arithmetic (value, add, subtract, multiply, divide, min, max, ceiling, if/else_if/else), names
    from `env`, then from the parsed `values`; an `if`'s limit is decided by `cond`, and a branch taken goes on from the
    value so far."""
    def term(v):
        if isinstance(v, (dict, list)):
            return evaluate(v, env, values, cond)
        if v in env:
            return env[v]
        try:
            return float(v)
        except ValueError:
            return term(values[v][1])
    out, taken = start, False
    for key, v in items(node):
        if key == "value":
            out = term(v)
        elif key == "add":
            out += term(v)
        elif key == "subtract":
            out -= term(v)
        elif key == "multiply":
            out *= term(v)
        elif key == "divide":
            out /= term(v)
        elif key == "min":
            out = max(out, term(v))
        elif key == "max":
            out = min(out, term(v))
        elif key == "ceiling" and v == "yes":
            out = math.ceil(out - 1e-9)
        elif key in ("if", "else_if", "else"):
            if key == "if":
                taken = False
            if taken:
                continue
            if key == "else" or cond(dict(items(v)).get("limit")):
                taken = True
                branch = [{k: ("=", b) for k, b in items(v) if k != "limit"}]
                out = evaluate(branch, env, values, cond, start=out)
    return out


class SizeAndCapTest(unittest.TestCase):
    """The owner's rulings, 2026-12-04 (the holding-requests spec § 9, decisions 8 and 9)."""

    @classmethod
    def setUpClass(cls):
        cls.values = {**parse(GM_VALUES), **parse(CORE_VALUES), **parse(ABROAD_VALUES)}

    def cap(self, profit_year, world_factor=1.0):
        """The cap of a firm whose smoothed size has settled at this profit a year (today's pounds)."""
        size = evaluate(self.values["te_pa_size_now"][1],
                        {"te_pa_profit_year_now": profit_year, "te_pa_world_factor_value": world_factor}, self.values)
        return evaluate(self.values["te_pa_cn_max_firm"][1], {"te_pa_v_size": size}, self.values)

    def test_the_profit_is_the_headquarters_profit_a_year(self):
        body = block(text(CORE_VALUES), "te_pa_profit_year_now")
        self.assertIn("scope:te_pa_hq = { add = weekly_profit }", body)
        self.assertRegex(body, r"every_scope_regional_hqs = \{\s*limit = \{ NOT = \{ this = scope:te_pa_hq \} \}\s*"
                               r"add = weekly_profit\s*\}")
        self.assertIn("multiply = te_pa_weeks_a_year", body)
        self.assertIn("min = 0", body)
        self.assertEqual(float(self.values["te_pa_weeks_a_year"][1]), 52)
        # Reused, not walked again: the world's GDP is the system's yearly cache and the Grand Monuments constant.
        self.assertIn("divide = te_pa_world_factor_value", block(text(CORE_VALUES), "te_pa_size_now"))
        self.assertEqual(evaluate(self.values["gm_world_gdp_1836"][1], {}, self.values), WORLD_GDP_1836)
        for rel, name in ((CORE_VALUES, "te_pa_profit_year_now"), (CORE_VALUES, "te_pa_size_now"),
                          (CORE_VALUES, "te_pa_size_after"), (ABROAD_VALUES, "te_pa_cn_max_firm"),
                          (CORE_EFFECTS, "te_pa_size_read"), (DEBUG_EFFECTS, "te_pa_debug_size")):
            self.assertNotIn("global_gdp_script_value", block(text(rel), name), name)
            self.assertNotIn("every_country", block(text(rel), name), name)

    def test_the_owners_examples(self):
        # July 1836, a new 1.15 game (the QA fixture save): the East India Company's weekly profit 16,572 to 29,567,
        # its latest 27,201; John Cockerill's 5,502, the next largest; the Hudson's Bay Company's 4,111.
        for weekly in (16_572, 21_128, 27_201, 29_567):
            self.assertEqual(self.cap(weekly * 52), 2, weekly)
        for weekly in (5_502, 4_111, 1_813, 1_234, 0):
            self.assertEqual(self.cap(weekly * 52), 1, weekly)
        # The owner's own figure: "an annual profit of ~900k ... they would get 2".
        self.assertEqual(self.cap(900_000), 2)
        # March 2020, the owner's game: SAP's weekly profit 83,219,474 at a world factor of 178.128, "~30".
        sap = self.cap(83_219_474 * 52, 178.128)
        self.assertIn(sap, (30, 31))
        # A step for each 0.2% of the world's GDP: just under and just over the first step.
        self.assertEqual(self.cap(0.0019 * WORLD_GDP_1836), 1)
        self.assertEqual(self.cap(0.0021 * WORLD_GDP_1836), 2)
        self.assertEqual(self.cap(0.0601 * WORLD_GDP_1836 * 3, 3), 31)

    def test_the_named_values(self):
        self.assertEqual(float(self.values["te_pa_cn_cap_per_share"][1]), 500)
        self.assertEqual(float(self.values["te_pa_cn_cap_min"][1]), 1)
        cap = block(text(ABROAD_VALUES), "te_pa_cn_max_firm")
        for line in ("value = te_pa_v_size", "multiply = te_pa_cn_cap_per_share", "divide = gm_world_gdp_1836",
                     "ceiling = yes", "min = te_pa_cn_cap_min"):
            self.assertIn(line, cap)
        # The owner's words are quoted where the number is set.
        self.assertIn("~500 times profit as a fraction of global GDP, rounded up", text(ABROAD_VALUES))

    def test_the_size_is_smoothed(self):
        body = self.values["te_pa_size_after"][1]
        w = float(self.values["te_pa_size_weight"][1])
        self.assertAlmostEqual(w, 0.33)
        first = evaluate(body, {"te_pa_size_now": 900.0}, self.values, cond=lambda limit: False)
        self.assertAlmostEqual(first, 900.0)
        later = evaluate(body, {"te_pa_size_now": 900.0, "var:te_pa_size": 300.0}, self.values,
                         cond=lambda limit: True)
        self.assertAlmostEqual(later, 300.0 * (1 - w) + 900.0 * w)

    def test_the_turn_reads_it_where_it_found_its_headquarters(self):
        turn = block(text(CORE_EFFECTS), "te_pa_turn")
        self.assertLess(turn.index("te_pa_read_power = yes"), turn.index("te_pa_size_read = yes"))
        self.assertLess(turn.index("te_pa_size_read = yes"), turn.index("te_pa_act = yes"))
        read = block(text(CORE_EFFECTS), "te_pa_size_read")
        self.assertRegex(read, r"limit = \{ exists = scope:te_pa_hq \}\s*"
                               r"set_variable = \{ name = te_pa_size value = te_pa_size_after \}")
        # One write site.
        writes = [p for p in (ROOT / "common").rglob("*.txt")
                  if re.search(r"name = te_pa_size value", p.read_text(encoding="utf-8-sig"))]
        self.assertEqual([p.name for p in writes], ["te_pa_core_effects.txt"])


class KeepWhatYouHaveTest(unittest.TestCase):
    """A firm over a cap that fell keeps every concession it holds: the cap is only ever an opening's "fewer than"."""

    def test_the_cap_is_read_only_before_an_opening(self):
        uses = []
        for path in sorted((ROOT / "common").rglob("*.txt")):
            for line in path.read_text(encoding="utf-8-sig").splitlines():
                if "te_pa_cn_max_firm" in line and not line.lstrip().startswith("#"):
                    uses.append((path.name, line.strip()))
        allowed = {
            ("te_pa_abroad_values.txt", "te_pa_cn_max_firm = {"),
            ("te_pa_abroad_values.txt", "limit = { te_pa_cn_max_firm > te_pa_cn_again_big_cap }"),
            ("te_pa_abroad_triggers.txt", "te_pa_v_cn_based_n < te_pa_cn_max_firm"),
            ("te_pa_trust_triggers.txt", "te_pa_v_cn_based_n < te_pa_cn_max_firm"),
            ("te_pa_trust_triggers.txt", "te_pa_cn_max_firm >= te_pa_dv_cap_min"),
            ("te_pa_debug_effects.txt", "limit = { te_pa_cn_max_firm > global_var:te_pa_sc_size_cap }"),
            ("te_pa_debug_effects.txt", "set_global_variable = { name = te_pa_sc_size_cap value = te_pa_cn_max_firm }"),
        }
        self.assertTrue(uses)
        for use in uses:
            self.assertIn(use, allowed)
        # The opening's gate and the diversifying firm's: "fewer than", never a count to cut down to.
        self.assertIn("te_pa_v_cn_based_n < te_pa_cn_max_firm",
                      block(text(ABROAD_TRIGGERS), "te_pa_can_open_concession_but_money"))
        self.assertIn("te_pa_v_cn_based_n < te_pa_cn_max_firm", block(text(TRUST_TRIGGERS), "te_pa_dv_can_concession"))

    def test_a_giant_looks_again_once_a_turn(self):
        values = {**parse(GM_VALUES), **parse(CORE_VALUES), **parse(ABROAD_VALUES)}
        self.assertIn("add = te_pa_cn_again_months_value", block(text(ABROAD_VALUES), "te_pa_cn_again_until"))
        body = values["te_pa_cn_again_months_value"][1]
        self.assertEqual(evaluate(body, {}, values, cond=lambda limit: False), 24)
        self.assertEqual(evaluate(body, {}, values, cond=lambda limit: True), 12)
        self.assertEqual(float(values["te_pa_cn_again_big_cap"][1]), 2)


class DiversifyTest(unittest.TestCase):
    """Rich firms diversify: a new kind only when the kinds it holds are full."""

    FUNDS_HOLDINGS = ("cartel", "press", "found", "lab", "town")

    @classmethod
    def setUpClass(cls):
        cls.triggers = text(TRUST_TRIGGERS)
        cls.effects = text(TRUST_EFFECTS)
        cls.values = {**parse(TRUST_VALUES), **parse(CORE_VALUES)}

    def full(self, strength, ceiling):
        """te_pa_dv_full_h, modelled on its text: not held, or within the slack of its ceiling (ceiling None: unset)."""
        body = block(self.triggers, "te_pa_dv_full_h")
        self.assertIn("te_pa_v_$H$ <= 0", body)
        self.assertIn("has_variable = te_pa_$H$_ceil", body)
        self.assertIn("te_pa_v_$H$ >= { value = var:te_pa_$H$_ceil subtract = te_pa_dv_full_slack }", body)
        slack = float(self.values["te_pa_dv_full_slack"][1])
        return strength <= 0 or (ceiling is not None and strength >= ceiling - slack)

    def test_full_means_every_funds_holding(self):
        full = block(self.triggers, "te_pa_dv_full")
        self.assertEqual(re.findall(r"te_pa_dv_full_h = \{ H = (\w+) \}", full), list(self.FUNDS_HOLDINGS))
        # The regulator is paid in Connections, which money does not buy.
        self.assertNotIn("H = reg", full)
        ready = block(self.triggers, "te_pa_dv_ready")
        for line in ("te_pa_dv_large = yes", "te_pa_dv_full = yes", "te_pa_retrenching = no",
                     "te_pa_private_ownership_ended = no"):
            self.assertIn(line, ready)
        self.assertIn("te_pa_dv_ready = yes", block(self.triggers, "te_pa_can_diversify"))
        self.assertEqual(float(self.values["te_pa_dv_cap_min"][1]), 2)

    def test_a_new_kind_only_when_the_current_ones_are_full(self):
        cases = {
            # strength, ceiling of each holding held: ready?
            "nothing held": ({}, True),
            "a press at its ceiling": ({"press": (70, 70)}, True),
            "a press a fraction under a ceiling that moved": ({"press": (69.4, 70)}, True),
            "a press with room": ({"press": (45, 70)}, False),
            "a cartel with room beside a full press": ({"press": (70, 70), "cartel": (61, 75)}, False),
            "a foundation founded this turn": ({"found": (5, None)}, False),
            "all full": ({"press": (70, 70), "cartel": (75, 75), "found": (40, 40), "town": (40, 40)}, True),
        }
        for name, (held, ready) in cases.items():
            with self.subTest(case=name):
                got = all(self.full(*held.get(h, (0, None))) for h in self.FUNDS_HOLDINGS)
                self.assertEqual(got, ready)

    def test_one_kind_at_home_a_turn_in_order_then_a_concession(self):
        do = block(self.effects, "te_pa_do_diversify")
        order = re.findall(r"(if|else_if) = \{\s*limit = \{ (te_pa_dv_can_\w+) = yes \}\s*(te_pa_do_\w+) = yes", do)
        self.assertEqual(order, [("if", "te_pa_dv_can_lab", "te_pa_do_found_lab"),
                                 ("else_if", "te_pa_dv_can_found", "te_pa_do_endow"),
                                 ("else_if", "te_pa_dv_can_town", "te_pa_do_welfare"),
                                 ("if", "te_pa_dv_can_concession", "te_pa_do_open_concession")])
        can = block(self.triggers, "te_pa_can_diversify")
        for kind in ("lab", "found", "town", "concession"):
            self.assertIn(f"te_pa_dv_can_{kind} = yes", can)

    def test_each_kind_at_its_own_price(self):
        self.assertIn("te_pa_v_funds >= te_pa_lab_spare_value", block(self.triggers, "te_pa_dv_can_lab"))
        self.assertIn("te_pa_wait_over = { VAR = te_pa_lab_again }", block(self.triggers, "te_pa_dv_can_lab"))
        self.assertIn("te_pa_v_funds >= te_pa_found_spare_value", block(self.triggers, "te_pa_dv_can_found"))
        town = block(self.triggers, "te_pa_dv_can_town")
        for line in ("te_pa_can_found_town = yes", "te_pa_can_welfare_but_money = yes",
                     "te_pa_can_afford = { AMOUNT = te_pa_welfare_cost_value }"):
            self.assertIn(line, town)
        # Soft caps, not eligibility gates: its share of the seat sets the town's ceiling, not whether it may found one.
        self.assertNotIn("te_pa_v_sn_employ", town)
        cn = block(self.triggers, "te_pa_dv_can_concession")
        for line in ("NOT = { var:te_pa_goal ?= 1 }", "NOT = { var:te_pa_goal ?= 5 }",
                     "te_pa_wait_over = { VAR = te_pa_cn_again }", "te_pa_v_funds >= te_pa_cn_spare_value"):
            self.assertIn(line, cn)
        # A diversifying firm's search looks where Dominance looks.
        has = block(text(ABROAD_TRIGGERS), "te_pa_cn_site_has")
        self.assertRegex(has, r"NOT = \{ scope:te_pa_cn_firm = \{ var:te_pa_goal \?= 1 \} \}\s*has_building = \$MAIN\$")

    def test_the_turn_diversifies_after_its_own_moves(self):
        act = block(self.effects, "te_pa_act")
        at = act.index("limit = { te_pa_can_diversify = yes }")
        self.assertLess(act.index("limit = { te_pa_can_open_concession = yes }"), at)
        self.assertLess(at, act.index("te_pa_can_undercut"))
        self.assertRegex(act, r"limit = \{ te_pa_can_diversify = yes \}\s*te_pa_do_diversify = yes")
        # Money with no better use: nothing is saved up for it.
        self.assertNotIn("te_pa_note_short = { VERB = diversify }", act)

    def test_no_player_or_ai_test(self):
        for rel, names in ((TRUST_TRIGGERS, ("te_pa_dv_large", "te_pa_dv_full_h", "te_pa_dv_full", "te_pa_dv_ready",
                                             "te_pa_dv_can_lab", "te_pa_dv_can_found", "te_pa_dv_can_town",
                                             "te_pa_dv_can_concession", "te_pa_can_diversify")),
                           (TRUST_EFFECTS, ("te_pa_do_diversify",)),
                           (CORE_EFFECTS, ("te_pa_size_read",)),
                           (ABROAD_VALUES, ("te_pa_cn_max_firm", "te_pa_cn_again_months_value"))):
            source = text(rel)
            for name in names:
                with self.subTest(name=name):
                    body = block(source, name)
                    self.assertNotIn("is_ai", body)
                    self.assertNotIn("is_player", body)


class SelfCheckTest(unittest.TestCase):
    def test_firm_size_logs_once_with_its_row(self):
        body = block(text(DEBUG_EFFECTS), "te_pa_debug_size")
        self.assertIn('debug_log = "TE_SELF_CHECK OK firm_size ', body)
        self.assertIn('debug_log = "TE_SELF_CHECK BROKEN firm_size ', body)
        self.assertIn("NOT = { has_global_variable = te_pa_sc_size_done }", body)
        self.assertIn("set_global_variable = { name = te_pa_sc_size_done value = 1 }", body)
        # Degenerate inputs left out: small firms can read 0 honestly.
        self.assertIn("te_pa_v_levels >= te_pa_sc_size_levels", body)
        # The verdict's figures are staged in globals, which a debug_log reads.
        for name in ("n", "pos", "main", "top", "cap"):
            self.assertIn(f"GetGlobalVariable('te_pa_sc_size_{name}')", body)
            self.assertIn(f"remove_global_variable = te_pa_sc_size_{name}", body)
        self.assertIn("te_pa_debug_size = yes", block(text(CORE_EFFECTS), "te_pa_size_read"))
        header = text(DEBUG_EFFECTS)[:text(DEBUG_EFFECTS).index("\nte_pa_")]
        self.assertIn("firm_size", header)
        self.assertRegex(text(PLAYTEST), r"\n\| `firm_size` ")


if __name__ == "__main__":
    unittest.main()
