"""Private Actors, giant firms (P4 of the play-test notes of 2026-12-04, "Giant firms hold too few holdings"; decision
P-d's first two steps; docs/systems/mod_systems/private_actors.md § Size).

What is pinned here:

- a firm's size is its headquarters' profit (the main one's weekly_profit and each regional one's, times 52) over the
  world factor, smoothed a third of the way a reading, read at the turn where the turn found its headquarters;
- the concession cap is 1000 times that profit's share of the world's GDP, rounded up, at least 2 (the owner's answers
  of 2026-12-05, which doubled #2369's 500 and raised its floor of 1): the East India Company gets 3 or 4 in July
  1836, every other 1836 firm 2, and SAP in the owner's 2020 game 61;
- a firm over a cap that fell keeps what it holds: the cap is read only as "fewer than" before an opening;
- a large firm (a profit of more than 0.2% of the world's GDP, a cap of 3 or more since the floor of 2) diversifies
  only when every holding it pays for in Funds is full, one new kind at home a turn in a fixed order and a concession
  under its cap, at each verb's own price; no player or AI test;
- the self-check firm_size logs its verdict once and has its play-test row, and its verdict's thresholds;
- a concession's Involvement add is held to its share of the room left below the engine's 10,000 (issue #2171), so a
  home's many concessions in one region stay within it together;
- a firm at or over its cap may still petition to restore a concession it holds whose basis lapsed.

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
ABROAD_EFFECTS = "common/scripted_effects/te_pa_abroad_effects.txt"
RIGHTS_TRIGGERS = "common/scripted_triggers/te_pa_rights_triggers.txt"
RIGHTS_EFFECTS = "common/scripted_effects/te_pa_rights_effects.txt"
CORE_TRIGGERS = "common/scripted_triggers/te_pa_core_triggers.txt"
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


def items3(node):
    for part in node if isinstance(node, list) else [node]:
        if isinstance(part, dict):
            for key, (op, value) in part.items():
                yield key, op, value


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


class World:
    """What a script value or trigger reads: names (script values, variables, globals, scope tests) from `env`, then
    the parsed `values`; `scopes` maps a scope key (`scope:x`, `every_scope_*`) to the list of envs it visits, each
    merged over the outer one."""

    def __init__(self, env: dict, values: dict, scopes: dict | None = None):
        self.env, self.values, self.scopes = env, values, scopes or {}

    def at(self, sub: dict) -> "World":
        return World({**self.env, **sub}, self.values, self.scopes)

    def term(self, v):
        if isinstance(v, (dict, list)):
            return self.value(v)
        if v in self.env:
            return self.env[v]
        try:
            return float(v)
        except ValueError:
            pass
        if v not in self.values:
            raise AssertionError(f"the model knows no {v}")
        node = self.values[v][1]
        return self.term(node) if isinstance(node, str) else self.value(node)

    def value(self, node, start: float = 0.0) -> float:
        """A script value's arithmetic: value, add, subtract, multiply, divide, min, max, ceiling, if/else_if/else (a
        branch taken goes on from the value so far), and scope blocks, each visit's ops going on from the value so far
        (an iterator's limit read in the visit)."""
        out, taken = start, False
        for key, v in items(node):
            if key == "value":
                out = self.term(v)
            elif key == "add":
                out += self.term(v)
            elif key == "subtract":
                out -= self.term(v)
            elif key == "multiply":
                out *= self.term(v)
            elif key == "divide":
                out /= self.term(v)
            elif key == "min":
                out = max(out, self.term(v))
            elif key == "max":
                out = min(out, self.term(v))
            elif key == "ceiling" and v == "yes":
                out = math.ceil(out - 1e-9)
            elif key in ("if", "else_if", "else"):
                if key == "if":
                    taken = False
                if taken:
                    continue
                limit = dict(items(v)).get("limit")
                if key == "else" or self.holds(limit):
                    taken = True
                    out = self.value([{k: ("=", b)} for k, b in items(v) if k != "limit"], out)
            elif key.startswith("scope:") or key.startswith("every_"):
                for visit in self.scopes.get(key, []):
                    world = self.at(visit)
                    limit = dict(items(v)).get("limit")
                    if limit is None or world.holds(limit):
                        out = world.value([{k: ("=", b)} for k, b in items(v) if k != "limit"], out)
            else:
                raise AssertionError(f"the model reads no {key}")
        return out

    def holds(self, node) -> bool:
        """A trigger block: every line holds (NOT, AND, OR, trigger_if/trigger_else, has_variable, exists, this, and
        comparisons whose sides are names or numbers; `?=` on an unset name is false)."""
        if node is None:
            return True
        result, branch_taken = True, False
        for key, op, v in items3(node):
            if key == "NOT":
                ok = not self.holds(v)
            elif key == "AND":
                ok = self.holds(v)
            elif key == "OR":
                ok = any(self.holds([{k: (o, b)}]) for k, o, b in items3(v))
            elif key == "trigger_if":
                limit = dict(items(v)).get("limit")
                branch_taken = self.holds(limit)
                ok = not branch_taken or self.holds([{k: (o, b)} for k, o, b in items3(v) if k != "limit"])
            elif key == "trigger_else":
                ok = branch_taken or self.holds(v)
            elif key == "has_variable":
                ok = v in self.env.get("__vars__", ())
            elif key == "exists":
                ok = v in self.env.get("__exists__", ())
            elif key == "this":
                ok = self.env.get("this") is not None and self.env.get("this") == self.env.get(v)
            elif callable(self.env.get(key)):
                ok = self.env[key](dict(items(v)))
            else:
                if op == "?=" and key not in self.env:
                    ok = False
                else:
                    a, b = self.term(key), self.term(v)
                    ok = {"=": a == b, "?=": a == b, ">": a > b, "<": a < b, ">=": a >= b, "<=": a <= b}[op]
            result = result and ok
        return result


class SizeAndCapTest(unittest.TestCase):
    """The owner's rulings, 2026-12-04 (the holding-requests spec § 9, decisions 8 and 9)."""

    @classmethod
    def setUpClass(cls):
        cls.values = {**parse(GM_VALUES), **parse(CORE_VALUES), **parse(ABROAD_VALUES)}

    def profit_year(self, hq_week, regional_weeks=(), hq_listed=False):
        """te_pa_profit_year_now run on its own text: the headquarters' weekly_profit and each regional
        headquarters' (the headquarters among them when the engine lists it there, which the limit leaves out)."""
        regional = [{"weekly_profit": w, "this": f"rhq{i}"} for i, w in enumerate(regional_weeks)]
        if hq_listed:
            regional.append({"weekly_profit": hq_week, "this": "hq"})
        world = World({"scope:te_pa_hq": "hq", "__exists__": {"scope:te_pa_hq"}}, self.values,
                      {"scope:te_pa_hq": [{"weekly_profit": hq_week, "this": "hq"}],
                       "every_scope_regional_hqs": regional})
        return world.value(self.values["te_pa_profit_year_now"][1])

    def cap_of_week(self, hq_week, world_factor=1.0, regional_weeks=()):
        """The cap of a firm whose smoothed size has settled at this week's profit (today's pounds)."""
        return self.cap(self.profit_year(hq_week, regional_weeks), world_factor)

    def cap(self, profit_year, world_factor=1.0):
        """The cap of a firm whose smoothed size has settled at this profit a year (today's pounds)."""
        size = World({"te_pa_profit_year_now": profit_year, "te_pa_world_factor_value": world_factor},
                     self.values).value(self.values["te_pa_size_now"][1])
        return World({"te_pa_v_size": size}, self.values).value(self.values["te_pa_cn_max_firm"][1])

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
        self.assertEqual(World({}, self.values).value(self.values["gm_world_gdp_1836"][1]), WORLD_GDP_1836)
        # Run, not only read: a year of the headquarters' and the regional headquarters' weekly profit, a loss read
        # as 0, the headquarters counted once where the engine lists it among its regional ones too, and nothing at
        # all where the turn found no headquarters.
        self.assertEqual(self.profit_year(1_000, (200, 300)), 1_500 * 52)
        self.assertEqual(self.profit_year(1_000, (200,), hq_listed=True), 1_200 * 52)
        self.assertEqual(self.profit_year(-5_000, (1_000,)), 0)
        no_hq = World({}, self.values, {"scope:te_pa_hq": [], "every_scope_regional_hqs": [{"weekly_profit": 9e9}]})
        self.assertEqual(no_hq.value(self.values["te_pa_profit_year_now"][1]), 0)
        for rel, name in ((CORE_VALUES, "te_pa_profit_year_now"), (CORE_VALUES, "te_pa_size_now"),
                          (CORE_VALUES, "te_pa_size_after"), (ABROAD_VALUES, "te_pa_cn_max_firm"),
                          (CORE_EFFECTS, "te_pa_turn"), (DEBUG_EFFECTS, "te_pa_debug_size")):
            self.assertNotIn("global_gdp_script_value", block(text(rel), name), name)
            self.assertNotIn("every_country", block(text(rel), name), name)

    def test_the_owners_examples(self):
        # The owner's answers of 2026-12-05: #2369's 500 doubled to 1000, and a floor of 2 in place of 1.
        # July 1836, a new 1.15 game (the QA fixture save): the East India Company's weekly profit 16,572 to 29,567
        # (0.21 to 0.38% of the world's GDP), its latest 27,201; John Cockerill's 5,502, the next largest; the Hudson's
        # Bay Company's 4,111.
        for weekly, cap in ((16_572, 3), (21_128, 3), (27_201, 4), (29_567, 4)):
            self.assertEqual(self.cap_of_week(weekly), cap, weekly)
        # Every other firm of 1836 at the floor, a firm with no profit too.
        for weekly in (5_502, 4_111, 1_813, 1_234, 0):
            self.assertEqual(self.cap_of_week(weekly), 2, weekly)
        # The owner's figure of 2026-12-04, "an annual profit of ~900k" (0.22%): 2 at 500, 3 now.
        self.assertEqual(self.cap(900_000), 3)
        # March 2020, the owner's game: SAP's weekly profit 83,219,474 at a world factor of 178.128 (6.01%): 31 at
        # 500, 61 now.
        self.assertEqual(self.cap_of_week(83_219_474, 178.128), 61)
        # Split between its headquarters and a regional one, the same.
        self.assertEqual(self.cap_of_week(60_000_000, 178.128, (23_219_474,)), 61)
        # The median firm of the owner's 2020 save, 0.0016% of the world's GDP: the floor.
        self.assertEqual(self.cap(0.000016 * WORLD_GDP_1836 * 178, 178), 2)
        # A step for each 0.1% of the world's GDP: the floor holds to 0.2%, then a step just over it.
        self.assertEqual(self.cap(0.0009 * WORLD_GDP_1836), 2)
        self.assertEqual(self.cap(0.0011 * WORLD_GDP_1836), 2)
        self.assertEqual(self.cap(0.0019 * WORLD_GDP_1836), 2)
        self.assertEqual(self.cap(0.0021 * WORLD_GDP_1836), 3)
        self.assertEqual(self.cap(0.0031 * WORLD_GDP_1836), 4)
        self.assertEqual(self.cap(0.0601 * WORLD_GDP_1836 * 3, 3), 61)

    def test_the_named_values(self):
        self.assertEqual(float(self.values["te_pa_cn_cap_per_share"][1]), 1000)
        self.assertEqual(float(self.values["te_pa_cn_cap_min"][1]), 2)
        cap = block(text(ABROAD_VALUES), "te_pa_cn_max_firm")
        for line in ("value = te_pa_v_size", "multiply = te_pa_cn_cap_per_share", "divide = gm_world_gdp_1836",
                     "ceiling = yes", "min = te_pa_cn_cap_min"):
            self.assertIn(line, cap)
        # The owner's words are quoted where the number is set: the ruling of 2026-12-04 and the answers of 2026-12-05.
        self.assertIn("~500 times profit as a fraction of global GDP, rounded up", text(ABROAD_VALUES))
        comments = re.sub(r"\n# ?", " ", text(ABROAD_VALUES))
        self.assertIn("What I want is that sizable firms feel sizable. If most of those at 1 are legitimately tiny, "
                      "then that is fine.", comments)
        self.assertIn("I think both is fine, those tiny ones would probably not have the finds to do much anyway, and "
                      "if they get funds I am not against them having a second concession.", comments)
        # The hover's step: 0.1% of the world's GDP a concession.
        step = World({}, self.values).value(self.values["te_pa_cn_cap_step_share"][1])
        self.assertAlmostEqual(step, 0.001)

    def test_the_size_is_smoothed(self):
        body = self.values["te_pa_size_after"][1]
        w = float(self.values["te_pa_size_weight"][1])
        self.assertAlmostEqual(w, 0.33)
        # The first reading, with no size yet, is taken whole; a later one moves the size a third of the way.
        first = World({"te_pa_size_now": 900.0, "__vars__": set()}, self.values).value(body)
        self.assertAlmostEqual(first, 900.0)
        later = World({"te_pa_size_now": 900.0, "var:te_pa_size": 300.0, "__vars__": {"te_pa_size"}},
                      self.values).value(body)
        self.assertAlmostEqual(later, 300.0 * (1 - w) + 900.0 * w)
        # A year's loss counts as 0 and drags the size down by a third, never below 0.
        loss = World({"te_pa_size_now": 0.0, "var:te_pa_size": 300.0, "__vars__": {"te_pa_size"}},
                     self.values).value(body)
        self.assertAlmostEqual(loss, 300.0 * (1 - w))

    def test_the_turn_reads_it_where_it_found_its_headquarters(self):
        turn = block(text(CORE_EFFECTS), "te_pa_turn")
        self.assertLess(turn.index("te_pa_read_power = yes"), turn.index("set_variable = { name = te_pa_size value = te_pa_size_after }"))
        self.assertLess(turn.index("set_variable = { name = te_pa_size value = te_pa_size_after }"), turn.index("te_pa_act = yes"))
        read = block(text(CORE_EFFECTS), "te_pa_turn")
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
            ("te_pa_rights_triggers.txt", "te_pa_v_cn_based_n < te_pa_cn_max_firm"),
            ("te_pa_trust_triggers.txt", "te_pa_v_cn_based_n < te_pa_cn_max_firm"),
            ("te_pa_trust_triggers.txt", "te_pa_cn_max_firm >= te_pa_dv_cap_min"),
            ("te_pa_debug_effects.txt", "limit = { te_pa_cn_max_firm > global_var:te_pa_sc_size_cap }"),
            ("te_pa_debug_effects.txt", "set_global_variable = { name = te_pa_sc_size_cap value = te_pa_cn_max_firm }"),
            ("te_pa_core_effects.txt", "set_variable = { name = te_pa_cn_cap_shown value = te_pa_cn_max_firm }"),
            # P3's concession on request: the cap a soft term of its price (§ 9 decision 5), and the hover's figure
            ("te_pa_hreq_values.txt", "subtract = te_pa_cn_max_firm"),
            # Build Works: a firm with a high concession cap builds again sooner (the brief of 2026-12-14)
            ("te_pa_wk_values.txt", "limit = { te_pa_cn_max_firm >= te_pa_wk_short_cap }"),
            ("te_pa_hreq_values.txt", "te_pa_hr_act_cn_max = { value = 0 scope:te_pa_act_firm ?= { add = te_pa_cn_max_firm } }"),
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
        self.assertEqual(World({"te_pa_cn_max_firm": 2}, values).value(body), 24)
        self.assertEqual(World({"te_pa_cn_max_firm": 3}, values).value(body), 12)
        self.assertEqual(World({"te_pa_cn_max_firm": 31}, values).value(body), 12)
        self.assertEqual(float(values["te_pa_cn_again_big_cap"][1]), 2)


class DiversifyTest(unittest.TestCase):
    """Rich firms diversify: a new kind only when the kinds it holds are full."""

    FUNDS_HOLDINGS = ("cartel", "press", "lch", "sec", "lob", "dat", "off", "found", "lab", "town")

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

    def test_no_record_tally_read_for_the_cartel_or_the_press(self):
        # Nothing writes te_pa_rec_cartel_open or te_pa_rec_press_open, so any reader of te_pa_rec_<h>_open called
        # for them is named at every load as used but never set. #2391 moved te_pa_dv_full onto te_pa_dv_full_one;
        # te_pa_dv_built, merged beside it the same day (#2389), still called te_pa_dv_full_h (2026-12-05).
        readers = r"(?:te_pa_dv_full_h|te_pa_rec_none_open|te_pa_rec_built_up)"
        call = re.compile(readers + r"\s*=\s*\{\s*H\s*=\s*(?:cartel|press)\b")
        for folder in ("common", "events"):
            for path in sorted((ROOT / folder).rglob("*.txt")):
                for n, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
                    code = line.split("#", 1)[0]
                    self.assertIsNone(call.search(code), f"{path.relative_to(ROOT)}:{n}: {line.strip()}")

    def test_full_means_every_funds_holding(self):
        full = block(self.triggers, "te_pa_dv_full")
        self.assertEqual(re.findall(r"te_pa_dv_full_(?:h|one) = \{ H = (\w+) \}", full), list(self.FUNDS_HOLDINGS))
        # The cartel and the press are one to a firm: their check reads no tally of records (te_pa_rec_<h>_open), which
        # nothing writes for them. The others are te_pa_dv_full_h's, which does.
        self.assertEqual(re.findall(r"te_pa_dv_full_one = \{ H = (\w+) \}", full), ["cartel", "press", "lch", "sec", "lob", "dat", "off"])
        one = block(self.triggers, "te_pa_dv_full_one")
        self.assertNotIn("te_pa_rec_none_open", one)
        h = block(self.triggers, "te_pa_dv_full_h")
        self.assertIn("te_pa_rec_none_open = { H = $H$ }", h)
        # Apart from that check, the two bodies are the same.
        def lines(body):
            return [ln.strip() for ln in body.splitlines() if ln.strip() and not ln.strip().startswith("#")]
        self.assertEqual([ln for ln in lines(h) if not ln.startswith("te_pa_rec_none_open")], lines(one))
        # The regulator is paid in Connections, which money does not buy.
        self.assertNotIn("H = reg", full)
        ready = block(self.triggers, "te_pa_dv_ready")
        # the owner, 2026-12-04: two of a kind building at once, so a further one of a kind it holds needs each kind
        # built up (te_pa_dv_built); a first of a kind, and a concession, still need every holding full
        for line in ("te_pa_dv_large = yes", "te_pa_dv_built = yes", "te_pa_retrenching = no",
                     "te_pa_private_ownership_ended = no"):
            self.assertIn(line, ready)
        built = block(self.triggers, "te_pa_dv_built")
        self.assertEqual(re.findall(r"te_pa_dv_full_one = \{ H = (\w+) \}", built), ["cartel", "press", "lch", "sec", "lob", "dat", "off"])
        self.assertEqual(re.findall(r"te_pa_rec_built_up = \{ H = (\w+) \}", built), ["found", "lab", "town"])
        self.assertIn("te_pa_dv_full = yes", block(self.triggers, "te_pa_dv_first"))
        for kind in ("lab", "found", "town"):
            self.assertIn(f"te_pa_dv_first = {{ H = {kind} }}", block(self.triggers, f"te_pa_dv_can_{kind}"))
        self.assertIn("te_pa_dv_full = yes", block(self.triggers, "te_pa_dv_can_concession"))
        self.assertIn("te_pa_dv_ready = yes", block(self.triggers, "te_pa_can_diversify"))
        self.assertEqual(float(self.values["te_pa_dv_cap_min"][1]), 3)

    def test_large_means_more_than_the_floor(self):
        # The owner's answers of 2026-12-05 doubled the cap and gave every firm at least 2. Diversifying stays with the
        # firms it took before, a profit of more than 0.2% of the world's GDP (a cap of 2 or more at the old 500 and
        # floor of 1, 3 or more now): at a line of 2 every firm, the smallest too, would be large.
        self.assertIn("te_pa_cn_max_firm >= te_pa_dv_cap_min", block(self.triggers, "te_pa_dv_large"))
        values = {**parse(GM_VALUES), **parse(CORE_VALUES), **parse(ABROAD_VALUES), **self.values}
        line = float(self.values["te_pa_dv_cap_min"][1])
        floor = float(values["te_pa_cn_cap_min"][1])
        self.assertGreater(line, floor)

        def cap(share):
            return World({"te_pa_v_size": share * WORLD_GDP_1836}, values).value(values["te_pa_cn_max_firm"][1])

        for share in (0.0, 0.000016, 0.0007, 0.0015, 0.0019):
            self.assertLess(cap(share), line, share)
        for share in (0.0021, 0.0035, 0.0601):
            self.assertGreaterEqual(cap(share), line, share)
        # The old rule's line, for comparison: ceil(500 x share) >= 2 from just over 0.2%.
        for share in (0.0019, 0.0021):
            self.assertEqual(max(1, math.ceil(500 * share)) >= 2, cap(share) >= line, share)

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
        do = block(self.effects, "te_pa_act")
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
        # the review of PR #2385, O2: the town at its seat while none stands there, else in its next state, so the
        # seat need not be free; still under its cap of towns and with a seat it keeps
        for line in ("te_pa_rec_under_cap = { H = town }", "te_pa_seat_kept = yes",
                     "var:te_pa_seat ?= { NOT = { has_variable = te_pa_st_town_str } }",
                     "te_pa_can_welfare_but_money = yes", "te_pa_can_afford = { AMOUNT = te_pa_welfare_cost_value }"):
            self.assertIn(line, town)
        self.assertNotIn("te_pa_can_found_town = yes", town)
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
        self.assertRegex(act, r"limit = \{ te_pa_can_diversify = yes \}(?:\s*#[^\n]*)*\s*if = \{\s*limit = \{ te_pa_dv_can_lab = yes \}")
        # Money with no better use: nothing is saved up for it.
        self.assertNotIn("te_pa_note_short = { VERB = diversify }", act)

    def test_no_player_or_ai_test(self):
        for rel, names in ((TRUST_TRIGGERS, ("te_pa_dv_large", "te_pa_dv_full_h", "te_pa_dv_full", "te_pa_dv_built",
                                             "te_pa_dv_ready", "te_pa_dv_first",
                                             "te_pa_dv_can_lab", "te_pa_dv_can_found", "te_pa_dv_can_town",
                                             "te_pa_dv_can_concession", "te_pa_can_diversify")),
                           (TRUST_EFFECTS, ("te_pa_act",)),
                           (CORE_EFFECTS, ("te_pa_turn",)),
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
        self.assertIn("te_pa_debug_size = yes", block(text(CORE_EFFECTS), "te_pa_turn"))
        header = text(DEBUG_EFFECTS)[:text(DEBUG_EFFECTS).index("\nte_pa_")]
        self.assertIn("firm_size", header)
        self.assertRegex(text(PLAYTEST), r"\n\| `firm_size` ")

    def test_the_verdict_runs_on_its_thresholds(self):
        values = parse(DEBUG_VALUES)
        self.assertEqual(float(values["te_pa_sc_size_top_line"][1]), 250)
        self.assertEqual(float(values["te_pa_sc_size_early_wf"][1]), 1.3)
        self.assertEqual(float(values["te_pa_sc_size_early_low"][1]), 2)
        self.assertEqual(float(values["te_pa_sc_size_early_high"][1]), 10)
        ok = parse(CORE_TRIGGERS)["te_pa_sc_size_ok"][1]

        def verdict(pos, top, early):
            env = {"global_var:te_pa_sc_size_pos": pos, "global_var:te_pa_sc_size_top": top}
            if early is not None:
                env["global_var:te_pa_sc_size_early"] = early
            return World(env, values).holds(ok)

        # A later game: some firm read a profit, and none a quarter of the world's GDP or more.
        self.assertTrue(verdict(1, 0.5, 0))
        self.assertTrue(verdict(37, 249.9, 0))
        self.assertTrue(verdict(37, 249.9, None))
        self.assertFalse(verdict(0, 0, 0), "every firm read 0")
        self.assertFalse(verdict(37, 250, 0), "a double count")
        # An early game: the East India Company's band, 2.13 to 3.80 per mille in the July 1836 fixture.
        for top in (2.13, 2.5, 3.8, 4.9, 5.65):
            self.assertTrue(verdict(5, top, 1), top)
        for top in (0.7, 1.1, 1.9, 11.3, 0):
            self.assertFalse(verdict(5, top, 1), top)
        # The early flag is set once, at the first reading, from the world factor.
        body = block(text(DEBUG_EFFECTS), "te_pa_debug_size")
        arm = body[body.index("NOT = { has_global_variable = te_pa_sc_size_n }"):body.index("change_global_variable")]
        self.assertRegex(arm, r"limit = \{ te_pa_world_factor_value < te_pa_sc_size_early_wf \}\s*"
                              r"set_global_variable = \{ name = te_pa_sc_size_early value = 1 \}")
        self.assertRegex(body, r"limit = \{ te_pa_sc_size_ok = yes \}\s*debug_log = \"TE_SELF_CHECK OK firm_size ")
        self.assertRegex(body, r"limit = \{ global_var:te_pa_sc_size_early \?= 1 \}\s*"
                               r"debug_log = \"TE_SELF_CHECK BROKEN firm_size scale ")
        self.assertIn("remove_global_variable = te_pa_sc_size_early", body)


class InvolvementShareTest(unittest.TestCase):
    """Issue #2171 with many concessions: each add is held to its share of the room the receiver's tier leaves below
    the engine's 10,000, the room over the region's concession slots that add to that receiver."""

    @classmethod
    def setUpClass(cls):
        cls.values = {**parse(GM_VALUES), **parse(CORE_VALUES), **parse(ABROAD_VALUES)}
        hold = block(text(ABROAD_EFFECTS), "te_pa_cn_inv_hold")
        m = re.search(r"set_variable = \{ name = te_pa_cn_w_add value = (\{[^{}]*\}) \}", hold)
        assert m, "te_pa_cn_inv_hold sets te_pa_cn_w_add from a value block"
        p = ParadoxFileParser()
        cls.held = p.parse_object(p.tokenize("{ x = " + m.group(1) + " }"))[0]["x"][1]

    @staticmethod
    def tier_top(score):
        """te_pa_inv_tier_top by the score (the tiers in te_pa_abroad_values.txt's comment)."""
        for floor, top in ((9000, 10000), (5000, 9000), (2500, 5000), (1000, 2500), (100, 1000)):
            if score >= floor:
                return top
        return 100

    def walk(self, score, asks, slots, tier_moves_at_once):
        """One quarter's walk: each ask held as te_pa_cn_inv_hold holds it, the score after it. `slots`: how many of
        the region's slots add to this receiver (te_pa_cn_adds_to), over states of two slots each."""
        states = [{"slots": {1, 2} if 2 * i + 1 < slots else {1}} for i in range((slots + 1) // 2)]
        scopes = {
            "scope:te_pa_inv_to": [{}],
            "scope:te_pa_cn_region": [{}],
            "every_scope_state": [{"te_pa_cn_adds_to": (lambda args, st=st: int(args["N"]) in st["slots"])}
                                  for st in states],
        }
        top = self.tier_top(score)
        for ask in asks:
            if tier_moves_at_once:
                top = self.tier_top(score)
            world = World({"var:te_pa_cn_w_add": ask, "te_pa_inv_tier_top": top}, self.values, scopes)
            add = world.value(self.held)
            self.assertLessEqual(add, ask)
            self.assertGreaterEqual(add, 0)
            score += add
        return score

    def test_the_hold_reads_the_share(self):
        self.assertIn("max = te_pa_inv_room_share_at", block(text(ABROAD_EFFECTS), "te_pa_cn_inv_hold"))
        share = block(text(ABROAD_VALUES), "te_pa_inv_room_share_at")
        self.assertIn("value = te_pa_inv_room_at", share)
        self.assertIn("divide = te_pa_inv_adders_at", share)
        adders = block(text(ABROAD_VALUES), "te_pa_inv_adders_at")
        self.assertEqual(re.findall(r"te_pa_cn_adds_to = \{ N = (\d) \}", adders), ["1", "2"])
        self.assertIn("min = 1", adders)
        # The receiver as the add's own branch picks it: a living protector's under its flag, the home's otherwise.
        adds_to = block(text(ABROAD_TRIGGERS), "te_pa_cn_adds_to")
        self.assertIn("has_variable = te_pa_c$N$_str", adds_to)
        self.assertRegex(adds_to, r"var:te_pa_c\$N\$_flag \?= 1\s*var:te_pa_c\$N\$_protector \?= \{\s*"
                                  r"is_country_alive = yes\s*this = scope:te_pa_inv_to")
        self.assertIn("var:te_pa_c$N$_home ?= scope:te_pa_inv_to", adds_to)

    def test_many_adds_in_one_pulse_stay_within_the_bound(self):
        # Twelve concessions of one home in one region at strength 80 ask 100 each (strength times 1.25); at
        # Pervasive the room is 1,000, so held to the room alone they would pass 10,000 together.
        asks = [100.0] * 12
        self.assertGreater(8_990 + sum(asks), 10_000)
        for at_once in (False, True):
            for score in (5_000, 8_000, 8_990, 8_999.9):
                self.assertLessEqual(self.walk(score, asks, 12, at_once), 10_000 + 1e-6, (score, at_once))
            # Rising through the tiers within the walk: from Influential, twelve asks of 125.
            self.assertLessEqual(self.walk(4_999, [125.0] * 12, 12, at_once), 10_000 + 1e-6)
            # Hegemonic leaves no room.
            self.assertEqual(self.walk(9_500, asks, 12, at_once), 9_500)
        # A slot counted but with nothing to add this quarter only makes the shares smaller.
        self.assertLessEqual(self.walk(8_990, [100.0] * 3, 12, False), 8_990 + 3 * 1_000 / 12 + 1e-6)
        # A lone concession keeps the whole room, as before.
        self.assertEqual(self.walk(8_990, [125.0], 1, False), 8_990 + 125)


class HeldAskTest(unittest.TestCase):
    """A firm at or over its cap may still petition for rights to restore a concession it holds whose basis lapsed;
    the petition opens nothing new for a held state."""

    def test_the_declare_trigger_waives_the_cap_for_a_held_ask(self):
        declare = block(text(RIGHTS_TRIGGERS), "te_pa_can_declare_rights")
        self.assertIn("te_pa_cn_may_look = yes", declare)
        self.assertNotIn("te_pa_can_open_concession_but_money", declare)
        self.assertRegex(declare, r"OR = \{\s*var:te_pa_cn_ask_held \?= 1\s*te_pa_v_cn_based_n < te_pa_cn_max_firm\s*\}")
        world = lambda held, based, cap: World(
            {"var:te_pa_cn_ask_held": held, "te_pa_v_cn_based_n": based, "te_pa_cn_max_firm": cap}, {})
        m = re.search(r"OR = \{[^{}]*\}", declare)
        p = ParadoxFileParser()
        node = p.parse_object(p.tokenize("{ " + m.group(0) + " }"))[0]
        self.assertTrue(world(1, 3, 2).holds(node), "over its cap, restoring one it holds")
        self.assertTrue(world(1, 2, 2).holds(node), "at its cap, restoring one it holds")
        self.assertTrue(world(0, 1, 2).holds(node), "under its cap, a new state")
        self.assertFalse(world(0, 2, 2).holds(node), "at its cap, a new state")
        # The look's other gates stay with the opening and with the petition alike.
        look = block(text(ABROAD_TRIGGERS), "te_pa_cn_may_look")
        for line in ("var:te_pa_goal ?= 1", "var:te_pa_goal ?= 5", "te_pa_retrenching = no",
                     "te_pa_private_ownership_ended = no", "te_pa_wait_over = { VAR = te_pa_cn_again }"):
            self.assertIn(line, look)
        but_money = block(text(ABROAD_TRIGGERS), "te_pa_can_open_concession_but_money")
        self.assertIn("te_pa_cn_may_look = yes", but_money)
        self.assertIn("te_pa_v_cn_based_n < te_pa_cn_max_firm", but_money)

    def test_a_held_state_opens_nothing_new(self):
        body = block(text(RIGHTS_EFFECTS), "te_pa_rights_open")
        # Everything it opens sits under "the firm holds no concession in the state"; a new opening there still
        # passes the cap (te_pa_can_open_concession), so the waiver restores and never adds.
        self.assertRegex(body, r"if = \{\s*limit = \{ NOT = \{ scope:te_pa_cn_pick = \{ te_pa_cn_holds_firm = yes \} \} \}"
                               r"\s*te_pa_drop = \{ VAR = te_pa_cn_again \}\s*if = \{\s*limit = \{\s*"
                               r"te_pa_can_open_concession = yes")
        self.assertEqual(body.count("te_pa_cn_open = yes"), 1)


if __name__ == "__main__":
    unittest.main()
