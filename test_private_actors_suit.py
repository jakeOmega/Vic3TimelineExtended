"""Private Actors, the cartel suit's chance and pressing the court (docs/systems/mod_systems/private_actors.md § The
State's Actions, Bring Suit; the owner, 2026-11-29).

The owner: "I don't think it is clear what the odds are for the Cartel suit beforehand. I also think it is a little
odd that an independent judiciary only works in your favor here - doesn't an independent judiciary also mean you
cannot influence it? Maybe we should allow spending authority to influence the result." What is pinned here:

- the chance is the named terms' sum, held to 5-95: the base, the case's strength (0.5 a point of the cartel's
  strength from the mid, 50), the firm's influence (0.3 a point of Connections and of a captured regulator) and the
  state's pressure (20 points for each 100 authority of its average over the case), the last two times the share of
  the court that can be swayed, (100 - Judicial Independence) / 100. Judicial Independence at 100 leaves the base and
  the case's strength alone; at 0 both influences count in full; a cartel at the mid adds nothing; a regulator
  captured in secret is in the roll and not in the figure the state is shown (ChanceTest, with a small evaluator of
  the committed script values);
- pressure is the average level over the case's months, so pressing only the last month of twelve buys a twelfth;
  the authority modifier's multiplier is the sum over the country's running suits, from one refresh site; every way
  a case ends clears its pressure; an AI government presses only what its free authority carries (PressureTest);
- the three hovers (Bring Suit, the card's line while the case runs, a petition's Grant) print the chance and its
  terms, each under the long-tooltip audit's 500; the three buttons on the cartel's card (HoverTest);
- no is_ai in the outcome; the approval cost of a state action never applies a modifier under 1 (OutcomeTest);
- pa5 (the owner, 2026-12-01): the Ministry of Consumer Protection's 5 a level in a suit against an unlawful cartel,
  the Ministry of Labor's 5 a level up or down in a labor case by its law, neither scaled by the court's share, and
  the PR's tables (MinistryTest); a sure case, at 95 before pressure, is not pressed (PressureTest).

Run: .venv/bin/python -m pytest test_private_actors_suit.py -q
"""

import itertools
import re
import unittest
from pathlib import Path

import long_tooltip_audit
from gui_test_helpers import pa_gui

ROOT = Path(__file__).resolve().parent
ACTIONS_VALUES = "common/script_values/te_pa_actions_values.txt"
WINDOW_VALUES = "common/script_values/te_pa_window_values.txt"
ACTIONS_EFFECTS = "common/scripted_effects/te_pa_actions_effects.txt"
ACTIONS_TRIGGERS = "common/scripted_triggers/te_pa_actions_triggers.txt"
SGUIS = "common/scripted_guis/te_pa_sguis.txt"
MODIFIERS = "common/static_modifiers/te_pa_modifiers.txt"
EVENTS = "events/te_pa_trust_events.txt"


def text(rel) -> str:
    return (ROOT / rel).read_text(encoding="utf-8-sig")


def block(rel: str, name: str) -> str:
    body = text(rel)
    start = body.index(f"\n{name} = {{")
    end = body.index("\n}", start)
    return body[start:end]


def no_comments(body: str) -> str:
    """Script or markup without its comments, keeping a `#` inside a string."""
    out = []
    for line in body.split("\n"):
        quoted = False
        for i, ch in enumerate(line):
            if ch == '"':
                quoted = not quoted
            elif ch == "#" and not quoted:
                line = line[:i]
                break
        out.append(line)
    return "\n".join(out)


def gui_type(name: str) -> str:
    """A GUI type's body, brace to brace, comments kept (a raw_text's "#R ...#!")."""
    body = pa_gui(ROOT)
    start = body.index(f"\ttype {name} = ")
    i = body.index("{", start)
    depth = 0
    for j in range(i, len(body)):
        if body[j] == "{":
            depth += 1
        elif body[j] == "}":
            depth -= 1
            if depth == 0:
                return body[start:j + 1]
    raise ValueError(name)


# ---------------------------------------------------------------------------
# A small evaluator of the script values, triggers and effects the suit uses
# ---------------------------------------------------------------------------

TOKEN = re.compile(r'"[^"]*"|[{}]|\?=|!=|<=|>=|<|>|=|[^\s{}<>=!?"]+')


OPS = {"=", "?=", "!=", "<=", ">=", "<", ">"}


def _pairs(tokens, i):
    out = []
    while tokens[i] != "}":
        key, op = tokens[i], tokens[i + 1]
        if op not in OPS:   # a bare item of a list ({ a b c })
            if key == "{":
                _value, i = _pairs(tokens, i + 1)
            else:
                out.append((key, None, None))
                i += 1
            continue
        if tokens[i + 2] == "{":
            value, i = _pairs(tokens, i + 3)
        else:
            value, i = tokens[i + 2], i + 3
        out.append((key, op, value))
    return out, i + 1


def definitions(folder: str) -> dict:
    """Every te_pa_* top-level entry in a folder: a literal's string, a block's (key, op, value) triples."""
    out = {}
    for path in sorted((ROOT / folder).glob("te_pa_*.txt")):
        tokens = TOKEN.findall(no_comments(path.read_text(encoding="utf-8-sig")))
        pairs, _ = _pairs(tokens + ["}"], 0)
        for key, _op, value in pairs:
            out[key] = value
    return out


class Scope:
    def __init__(self, kind, owner=None, companies=(), **vars):
        self.kind, self.owner, self.companies, self.vars = kind, owner, list(companies), dict(vars)
        self.values = {}


class Engine:
    VALUES = None
    TRIGGERS = None
    EFFECTS = None

    def __init__(self, **values):
        cls = type(self)
        if cls.VALUES is None:
            cls.VALUES = definitions("common/script_values")
            cls.TRIGGERS = definitions("common/scripted_triggers")
            cls.EFFECTS = definitions("common/scripted_effects")
        # The cartel's law and the exemption are not modeled: lawful and shielded read no unless a test says so
        # (by name here, or on a firm's own values).
        self.overrides = {"te_pa_cartel_lawful": 0, "te_pa_cartel_immune": 0, **values}
        self.saved = {}
        self.modifiers = {}
        # every add_modifier run, in order: two in one effect are two copies, since a remove cannot see an add made
        # earlier in the same effect (scripting_best_practices.md)
        self.adds = []
        # the scope `this = root` compares with, where a test gives one
        self.root = None
        # scripted effects a test leaves unrun (the steps of a caller beside the one it checks)
        self.skip = set()

    # values -----------------------------------------------------------------
    def ev(self, arg, s):
        if isinstance(arg, list):
            return self.run_value(arg, s, 0.0)
        try:
            return float(arg)
        except ValueError:
            pass
        if arg.startswith("var:"):
            return float(s.vars[arg[4:]])
        if arg.startswith("scope:"):
            name, _, var = arg[6:].partition(".var:")
            return float(self.saved[name].vars[var])
        if arg in s.values:
            return float(s.values[arg])
        if arg in self.overrides:
            return float(self.overrides[arg])
        body = self.VALUES[arg]
        return float(body) if isinstance(body, str) else self.run_value(body, s, 0.0)

    def run_value(self, pairs, s, v):
        taken = False
        for key, op, arg in pairs:
            if key in ("if", "else_if", "else"):
                if key == "if":
                    taken = False
                if taken:
                    continue
                limit = next((a for k, _o, a in arg if k == "limit"), [])
                if key != "else" and not self.trig(limit, s):
                    continue
                taken = True
                v = self.run_value([p for p in arg if p[0] != "limit"], s, v)
            elif key == "value":
                v = self.ev(arg, s)
            elif key == "add":
                v += self.ev(arg, s)
            elif key == "subtract":
                v -= self.ev(arg, s)
            elif key == "multiply":
                v *= self.ev(arg, s)
            elif key == "divide":
                v /= self.ev(arg, s)
            elif key == "min":
                v = max(v, self.ev(arg, s))
            elif key == "max":
                v = min(v, self.ev(arg, s))
            elif key == "round":
                v = float(int(v + 0.5) if v >= 0 else -int(-v + 0.5))
            elif key == "owner":
                v = self.run_value(arg, s.owner, v)
            elif key == "every_company":
                limit = next((a for k, _o, a in arg if k == "limit"), [])
                for c in s.companies:
                    if self.trig(limit, c):
                        v = self.run_value([p for p in arg if p[0] != "limit"], c, v)
            elif key.startswith("var:"):
                target = s.vars.get(key[4:])
                if isinstance(target, Scope):
                    v = self.run_value(arg, target, v)
                elif op != "?=":
                    raise KeyError(key)
            else:
                raise NotImplementedError(f"value key {key}")
        return v

    # triggers ---------------------------------------------------------------
    def trig(self, pairs, s) -> bool:
        return all(self.one(key, op, arg, s) for key, op, arg in pairs)

    def one(self, key, op, arg, s) -> bool:
        if key == "has_variable":
            return arg in s.vars
        if key == "NOT":
            assert len(arg) == 1, "a NOT of one child"
            return not self.trig(arg, s)
        if key == "OR":
            return any(self.one(k, o, a, s) for k, o, a in arg)
        if key == "AND":
            return self.trig(arg, s)
        if key == "owner":
            return self.trig(arg, s.owner)
        if key == "always":
            return arg == "yes"
        if key == "this" and arg == "root":
            return s is self.root
        if key == "has_modifier":
            return (id(s), arg) in self.modifiers
        if key == "has_law":
            return arg.removeprefix("law_type:") in getattr(s, "laws", ())
        if key.startswith("var:") and op == "?=":
            return key[4:] in s.vars and float(s.vars[key[4:]]) == self.ev(arg, s)
        if op == "=" and arg in ("yes", "no"):
            if key in s.values:
                result = bool(s.values[key])
            elif key in self.overrides:
                result = bool(self.overrides[key])
            else:
                result = self.trig(self.TRIGGERS[key], s)
            return result == (arg == "yes")
        left, right = self.ev(key, s), self.ev(arg, s)
        return {"<": left < right, ">": left > right, "<=": left <= right, ">=": left >= right,
                "=": left == right}[op]

    # effects ----------------------------------------------------------------
    @classmethod
    def substitute(cls, node, params):
        """A scripted effect's body with its $X$ arguments put in."""
        if isinstance(node, list):
            return [(cls.substitute(k, params), o, cls.substitute(a, params)) for k, o, a in node]
        if isinstance(node, str):
            return re.sub(r"\$(\w+)\$", lambda m: params[m.group(1)], node)
        return node

    def run(self, pairs, s):
        taken = False
        for key, op, arg in pairs:
            if key in ("if", "else_if", "else"):
                if key == "if":
                    taken = False
                if taken:
                    continue
                limit = next((a for k, _o, a in arg if k == "limit"), [])
                if key != "else" and not self.trig(limit, s):
                    continue
                taken = True
                self.run([p for p in arg if p[0] != "limit"], s)
                continue
            taken = False
            args = {k: a for k, _o, a in arg} if isinstance(arg, list) else {}
            if key == "set_variable":
                s.vars[args["name"]] = self.ev(args["value"], s)
            elif key == "change_variable":
                if "add" in args:
                    s.vars[args["name"]] = float(s.vars[args["name"]]) + self.ev(args["add"], s)
                else:
                    s.vars[args["name"]] = float(s.vars[args["name"]]) - self.ev(args["subtract"], s)
            elif key == "remove_variable":
                del s.vars[arg]
            elif key == "te_pa_drop":
                s.vars.pop(args["VAR"], None)
            elif key == "save_scope_as":
                self.saved[arg] = s
            elif key == "owner":
                self.run(arg, s.owner)
            elif key in ("hidden_effect",):
                self.run(arg, s)
            elif key == "custom_tooltip":
                if isinstance(arg, list):
                    self.run([p for p in arg if p[0] != "text"], s)
            elif key == "every_company":
                limit = args.get("limit", [])
                for c in list(s.companies):
                    if self.trig(limit, c):
                        self.run([p for p in arg if p[0] != "limit"], c)
            elif key == "remove_modifier":
                self.modifiers.pop((id(s), arg), None)
            elif key == "remove_modifier_if_exists_effect":
                self.modifiers.pop((id(s), args["MODIFIER"]), None)
            elif key == "add_modifier":
                self.modifiers[(id(s), args["name"])] = self.ev(args.get("multiplier", "1"), s)
                self.adds.append((id(s), args["name"]))
            elif key.startswith("scope:"):
                self.run(arg, self.saved[key[6:]])
            elif key in self.skip:
                continue
            elif arg == "yes" and key in self.EFFECTS:
                self.run(self.EFFECTS[key], s)
            elif isinstance(arg, list) and key in self.EFFECTS:
                self.run(self.substitute(self.EFFECTS[key], args), s)
            else:
                raise NotImplementedError(f"effect key {key}")


def top_blocks(rel_glob: str) -> dict:
    """{entity: [its blocks' text]} over the mod's files matching a glob: every top-level definition and INJECT of it."""
    out = {}
    for path in sorted(ROOT.glob(rel_glob)):
        body = no_comments(path.read_text(encoding="utf-8-sig"))
        for m in re.finditer(r"(?m)^(?:INJECT:|REPLACE:)?(\w+) = \{", body):
            depth, i = 0, m.end() - 1
            for j in range(i, len(body)):
                depth += {"{": 1, "}": -1}.get(body[j], 0)
                if depth == 0:
                    out.setdefault(m.group(1), []).append(body[i:j + 1])
                    break
    return out


def carried(rel_glob: str, entity: str, field: str) -> float:
    """What an entity (a law, an institution) carries of a modifier field, over all its blocks."""
    blocks = top_blocks(rel_glob).get(entity, [])
    return sum(float(n) for block in blocks for n in re.findall(rf"\b{field} = (-?[\d.]+)", block))


CARTEL_FIELD = "country_cartel_suit_chance_add"
LABOR_FIELD = "country_labor_case_chance_add"
CONN_FIELD = "country_firm_connections_in_court_mult"
# the carriers' sizes, a level of investment (pa5: one source each, the institution and the laws)
CARTEL_SIZE = carried("common/institutions/*.txt", "institution_ministry_of_consumer_protection", CARTEL_FIELD)
LABOR_SIZES = {law: carried("common/laws/*.txt", law, LABOR_FIELD)
               for law in ("law_pro_labor_ministry_of_labor", "law_pro_capital_ministry_of_labor")}
CONN_LAWS = ("law_neocameralism", "law_contracted_administration", "law_oligarchy", "law_wealth_voting",
             "law_hereditary_bureaucrats")
CONN_WEIGHTS = {law: carried("common/laws/*.txt", law, CONN_FIELD) for law in CONN_LAWS}
# vanilla's variants of two of them carry their parent's line (test_law_variant_parity.py holds every variant to it)
CONN_VARIANTS = {"law_crownland_diets": "law_hereditary_bureaucrats", "law_organic_regulation": "law_oligarchy"}


def country(ji=None, authority=0.0, firms=(), ministry=0, labor_ministry=0, laws=(), conn_mult=None):
    """A country: its Judicial Independence, free authority, levels of investment in the Ministry of Consumer
    Protection and the Ministry of Labor (the engine's quoted reads, stood in for), the laws it holds, and the modifier
    sums those give (the carriers' sizes; conn_mult, where given, in place of the laws' Connections weight)."""
    c = Scope("country", companies=firms)
    if ji is not None:
        c.vars["te_judicial_independence"] = ji
    c.values["te_pa_free_authority"] = authority
    c.values["te_pa_consumer_ministry_level"] = ministry
    c.values["te_pa_labor_ministry_level"] = labor_ministry
    c.laws = set(laws)
    c.values[f"modifier:{CARTEL_FIELD}"] = ministry * CARTEL_SIZE
    c.values[f"modifier:{LABOR_FIELD}"] = labor_ministry * sum(LABOR_SIZES.get(law, 0) for law in laws)
    c.values[f"modifier:{CONN_FIELD}"] = (sum(CONN_WEIGHTS.get(law, 0) for law in laws)
                                          if conn_mult is None else conn_mult)
    for f in firms:
        f.owner = c
    return c


def firm(cartel=76.0, conn=26.0, reg=0.0, reg_known=1, month=0, **vars):
    f = Scope("company", **vars)
    f.vars.update(te_pa_cartel=cartel, te_pa_cartel_proven=1, te_pa_conn=conn)
    if reg:
        f.vars.update(te_pa_reg=reg, te_pa_reg_known=reg_known)
    return f


def expected(cartel, conn, reg, ji, avg_authority, reg_seen=True, ministry=0, conn_weight=1.0):
    """The owner's terms (centered at the coordinator's 50, accepted by the owner), in Python, with the Ministry of
    Consumer Protection's 5 a level (the owner, 2026-12-01) outside the court's share, and the Connections weighed by
    the laws (pa5: 1 to 2)."""
    sway = (100 - ji) / 100
    raw = (50 + 0.5 * (cartel - 50) + 5 * ministry - 0.3 * (conn * conn_weight + (reg if reg_seen else 0)) * sway
           + avg_authority / 100 * 20 * sway)
    return float(min(95, max(5, int(raw + 0.5))))


# ---------------------------------------------------------------------------

class ChanceTest(unittest.TestCase):
    def chance(self, f, name="te_pa_case_chance_value", month=100):
        return Engine(te_history_month_index=month).ev(name, f)

    def test_the_named_terms(self):
        values = Engine.VALUES or Engine().VALUES
        for name, want in (("te_pa_case_base", "50"), ("te_pa_suit_strength_per", "0.5"),
                           ("te_pa_suit_strength_mid", "50"), ("te_pa_case_conn_per", "0.3"),
                           ("te_pa_case_reg_per", "0.3"), ("te_pa_suit_press_authority", "100"),
                           ("te_pa_suit_press_heavy_authority", "200"), ("te_pa_suit_press_points", "20"),
                           ("te_pa_case_min", "5"), ("te_pa_case_max", "95")):
            with self.subTest(value=name):
                self.assertEqual(values[name], want)
        self.assertNotIn("te_pa_case_ji_per", values, "Judicial Independence adds nothing of its own")
        # each term marked a first guess and whose it is
        head = text(ACTIONS_VALUES)
        head = head[head.index("# Bring suit"):head.index("te_pa_case_months = ")]
        for word in ("first guess", "the owner", "coordinator", "Great, thanks! I think I like your formula."):
            self.assertIn(word, head)

    def test_the_chance_is_the_terms_sum_held_to_5_95(self):
        for cartel, conn, reg, ji, avg in itertools.product((0, 20, 50, 76, 100), (0, 26, 90), (0, 40),
                                                            (0, 30, 50, 100), (0, 100, 200)):
            f = firm(cartel, conn, reg, te_pa_case_end=112, te_pa_case_press_sum=avg * 12,
                     te_pa_case_press_n=12)
            country(ji, firms=[f])
            with self.subTest(cartel=cartel, conn=conn, reg=reg, ji=ji, avg=avg):
                # at the verdict: no month left, the case's mark gone first
                del f.vars["te_pa_case_end"]
                self.assertEqual(self.chance(f), expected(cartel, conn, reg, ji, avg))

    def test_judicial_independence_at_100_leaves_the_base_and_the_strength(self):
        for conn, reg, avg in itertools.product((0, 50, 100), (0, 60), (0, 200)):
            f = firm(76, conn, reg, te_pa_case_press_sum=avg * 12, te_pa_case_press_n=12)
            country(100, firms=[f])
            with self.subTest(conn=conn, reg=reg, avg=avg):
                self.assertEqual(self.chance(f), 63.0)
                self.assertEqual(Engine().ev("te_pa_case_influence_term", f), 0.0)
                self.assertEqual(Engine().ev("te_pa_case_press_term", f), 0.0)

    def test_at_0_both_influences_count_in_full(self):
        f = firm(50, 26, 40, te_pa_case_press_sum=2400, te_pa_case_press_n=12)
        country(0, firms=[f])
        e = Engine()
        self.assertAlmostEqual(e.ev("te_pa_case_influence_term", f), -0.3 * 66)
        self.assertAlmostEqual(e.ev("te_pa_case_press_term", f), 40.0)
        # no reading: the middle, half of each
        f2 = firm(50, 26, 40, te_pa_case_press_sum=2400, te_pa_case_press_n=12)
        country(None, firms=[f2])
        self.assertAlmostEqual(e.ev("te_pa_case_press_term", f2), 20.0)
        self.assertAlmostEqual(e.ev("te_pa_case_influence_term", f2), -0.15 * 66)

    def test_the_centering(self):
        """A cartel at the mid adds nothing; the mid stays a named value, so 0 gives the owner's literal form."""
        e = Engine()
        for ji in (0, 50, 100):
            f = firm(50, 0)
            country(ji, firms=[f])
            self.assertEqual(e.ev("te_pa_case_strength_term", f), 0.0)
        f = firm(76, 0)
        country(100, firms=[f])
        self.assertEqual(e.ev("te_pa_case_strength_term", f), 13.0)
        self.assertEqual(Engine(te_pa_suit_strength_mid=0).ev("te_pa_case_strength_term", f), 38.0)
        weak = firm(20, 0)
        country(100, firms=[weak])
        self.assertEqual(e.ev("te_pa_case_chance_value", weak), 35.0)
        term = no_comments(block(ACTIONS_VALUES, "te_pa_case_strength_term"))
        self.assertIn("subtract = te_pa_suit_strength_mid", term)

    def test_no_strength_or_pressure_in_another_kind_of_case(self):
        """A labor case and Enforce the Order's have no cartel to prove and no card to press them from: their kind's
        mark stands through the roll, so the firm's cartel, if it holds one, is not read."""
        e = Engine()
        for mark in ("te_pa_case_labor", "te_pa_case_defy"):
            f = firm(100, 0, te_pa_case_press_sum=2400, te_pa_case_press_n=12, **{mark: 1})
            country(0, firms=[f])
            with self.subTest(mark=mark):
                self.assertEqual(e.ev("te_pa_case_chance_value", f), 50.0)
        for rel, name, mark in (("common/scripted_effects/te_pa_workforce_effects.txt", "te_pa_labor_case_verdict",
                                 "te_pa_case_labor"),
                                ("common/scripted_effects/te_pa_protect_effects.txt", "te_pa_pr_defy_verdict",
                                 "te_pa_case_defy")):
            body = block(rel, name)
            with self.subTest(verdict=name):
                self.assertLess(body.index("chance = te_pa_case_chance_value"),
                                body.index(f"te_pa_drop = {{ VAR = {mark} }}"))

    def test_a_secret_regulator_is_in_the_roll_and_not_in_the_figure_shown(self):
        e = Engine()
        f = firm(76, 26, 40, reg_known=0)
        country(0, firms=[f])
        self.assertEqual(e.ev("te_pa_case_chance_value", f), expected(76, 26, 40, 0, 0))
        self.assertEqual(e.ev("te_pa_case_chance_shown_value", f), expected(76, 26, 40, 0, 0, reg_seen=False))
        self.assertEqual(e.ev("te_pa_case_influence_shown_term", f), -0.3 * 26)
        f.vars["te_pa_reg_known"] = 1
        self.assertEqual(e.ev("te_pa_case_chance_shown_value", f), e.ev("te_pa_case_chance_value", f))
        shown = no_comments(block(ACTIONS_VALUES, "te_pa_case_influence_shown_term"))
        self.assertIn("te_pa_reg_shown_value", shown)
        self.assertNotIn("te_pa_v_reg", shown)
        # every figure the state is shown reads the shown value
        for name in ("te_pa_page_case_chance", "te_pa_page_case_influence"):
            self.assertNotIn("te_pa_case_influence_term", no_comments(block(WINDOW_VALUES, name)))
        for name in ("te_pa_mv_case_chance", "te_pa_mv_case_influence"):
            self.assertNotIn("_term }", no_comments(block(ACTIONS_VALUES, name)).replace("_shown_term }", ""))

    def test_the_worked_cases(self):
        """The report's table: a cartel at 76 with Connections 26 and no regulator, and a weak one at 20."""
        table = {(76, 0): (55, 75, 95), (76, 50): (59, 69, 79), (76, 100): (63, 63, 63),
                 (20, 0): (27, 47, 67), (20, 50): (31, 41, 51), (20, 100): (35, 35, 35)}
        for (cartel, ji), want in table.items():
            for avg, chance in zip((0, 100, 200), want):
                f = firm(cartel, 26, te_pa_case_press_sum=avg * 12, te_pa_case_press_n=12)
                country(ji, firms=[f])
                with self.subTest(cartel=cartel, ji=ji, avg=avg):
                    self.assertEqual(Engine().ev("te_pa_case_chance_value", f), chance)


def ministry_max(institution: str) -> int:
    """The most levels of investment an institution can reach: what every law and technology adds to its maximum."""
    pattern = re.compile(rf"country_institution_{institution}_max_investment_add = (\d+)")
    by_law = [int(n) for path in (ROOT / "common/laws").glob("*.txt")
              for n in pattern.findall(no_comments(path.read_text(encoding="utf-8-sig")))]
    by_tech = [int(n) for path in (ROOT / "common/technology").rglob("*.txt")
               for n in pattern.findall(no_comments(path.read_text(encoding="utf-8-sig")))]
    # the laws of one group hold the institution one at a time: the largest of them, and every technology
    return max(by_law) + sum(by_tech)


class MinistryTest(unittest.TestCase):
    """pa5 (the owner, 2026-12-01): the Ministry of Consumer Protection adds 5 a level to a cartel suit's chance where
    the law forbids the cartel; the Ministry of Labor moves a labor case's 5 a level, up under Pro-Labor and down
    under Pro-Capital. Each is part of the case, not influence (the court's share does not scale it), read at the
    verdict, and held only by the chance's 5-95. The tables are the PR's "Intended balance"."""

    PRO_LABOR, PRO_CAPITAL = "law_pro_labor_ministry_of_labor", "law_pro_capital_ministry_of_labor"

    def test_the_carriers_and_the_reads(self):
        """pa5 (the owner, 2026-12-01: "so you can see the effect from the institution"): each size sits on its
        carrier alone, a registered script-only type the term reads from the country's modifier sum."""
        values = Engine().VALUES
        self.assertEqual(CARTEL_SIZE, 5.0)
        self.assertEqual(LABOR_SIZES, {"law_pro_labor_ministry_of_labor": 5.0, "law_pro_capital_ministry_of_labor": -5.0})
        for gone in ("te_pa_suit_ministry_per_level", "te_pa_case_labor_ministry_pro_labor",
                     "te_pa_case_labor_ministry_pro_capital"):
            self.assertNotIn(gone, values, "the carrier is the one source")
        self.assertEqual(carried("common/laws/*.txt", "law_no_ministry_of_labor", LABOR_FIELD), 0.0)
        # the Consumer Protection line on the institution's own modifier (once a level), Labor's on the two laws'
        # institution_modifier
        inst = top_blocks("common/institutions/*.txt")["institution_ministry_of_consumer_protection"]
        self.assertTrue(any(re.search(r"modifier = \{[^{}]*" + CARTEL_FIELD, b) for b in inst))
        laws = top_blocks("common/laws/*.txt")
        for law in LABOR_SIZES:
            self.assertTrue(any(re.search(r"institution_modifier = \{[^{}]*" + LABOR_FIELD, b) for b in laws[law]), law)
        # the terms read the sums, the has_law branches gone
        for name, field in (("te_pa_case_ministry_term", CARTEL_FIELD), ("te_pa_case_labor_ministry_term", LABOR_FIELD)):
            body = no_comments(block(ACTIONS_VALUES, name))
            with self.subTest(term=name):
                self.assertIn(f"owner = {{ add = modifier:{field} }}", body)
                self.assertNotIn("has_law", body)
                self.assertNotIn("_level", body)
        # the level by the quoted call form an organization's Home Affairs level uses (the firms' exposure chance used
        # it for the police and Home Affairs until their carriers, 2026-12-04): the self-checks'
        for name, institution in (("te_pa_consumer_ministry_level", "institution_ministry_of_consumer_protection"),
                                  ("te_pa_labor_ministry_level", "institution_ministry_of_labor")):
            self.assertEqual(values[name], [("value", "=", f'"institution_investment_level({institution})"')])
        self.assertIn('"institution_investment_level(institution_home_affairs)"',
                      no_comments(block("common/script_values/te_pa_org_values.txt", "te_pa_org_home_affairs_level")))
        # the most each can reach, as the values' comment says
        self.assertEqual(ministry_max("ministry_of_consumer_protection"), 9, "update te_pa_actions_values.txt's note")
        self.assertEqual(ministry_max("ministry_of_labor"), 9, "update te_pa_actions_values.txt's note")
        raw = text(ACTIONS_VALUES).replace("\n# ", " ")    # the note is a comment, rewrapped
        self.assertIn("so nine at most: 45 points,", raw)
        self.assertIn("so nine at most: 45 points either way", raw)

    def test_the_suit_table(self):
        """An unlawful cartel the state knows of: strength 40, 60 and 80; the ministry at 0, 2, 4 and its most (9);
        Connections 20 and 60; the court half and fully independent; no pressure, and Heavy Pressure held throughout.
        The ministry at 0 is the old chance."""
        table = {  # (strength, Connections, Judicial Independence): per ministry level 0, 2, 4, 9: (none, Heavy)
            (40, 20, 50): ((42, 62), (52, 72), (62, 82), (87, 95)),
            (40, 60, 50): ((36, 56), (46, 66), (56, 76), (81, 95)),
            (40, 20, 100): ((45, 45), (55, 55), (65, 65), (90, 90)),
            (40, 60, 100): ((45, 45), (55, 55), (65, 65), (90, 90)),
            (60, 20, 50): ((52, 72), (62, 82), (72, 92), (95, 95)),
            (60, 60, 50): ((46, 66), (56, 76), (66, 86), (91, 95)),
            (60, 20, 100): ((55, 55), (65, 65), (75, 75), (95, 95)),
            (60, 60, 100): ((55, 55), (65, 65), (75, 75), (95, 95)),
            (80, 20, 50): ((62, 82), (72, 92), (82, 95), (95, 95)),
            (80, 60, 50): ((56, 76), (66, 86), (76, 95), (95, 95)),
            (80, 20, 100): ((65, 65), (75, 75), (85, 85), (95, 95)),
            (80, 60, 100): ((65, 65), (75, 75), (85, 85), (95, 95)),
        }
        for (cartel, conn, ji), row in table.items():
            for level, pair in zip((0, 2, 4, 9), row):
                for avg, want in zip((0, 200), pair):
                    f = firm(cartel, conn, te_pa_case_press_sum=avg * 12, te_pa_case_press_n=12)
                    country(ji, firms=[f], ministry=level)
                    with self.subTest(cartel=cartel, conn=conn, ji=ji, level=level, avg=avg):
                        self.assertEqual(Engine().ev("te_pa_case_chance_value", f), want)
                        self.assertEqual(want, expected(cartel, conn, 0, ji, avg, ministry=level))
                        if level == 0:
                            self.assertEqual(want, expected(cartel, conn, 0, ji, avg))

    def test_the_ministry_is_part_of_the_case_not_influence(self):
        """5 a level whatever the court's share: an independent court still weighs the ministry's evidence."""
        e = Engine()
        for ji in (0, 50, 100, None):
            for level in (0, 1, 2, 9):
                f = firm(60, 40)
                country(ji, firms=[f], ministry=level)
                with self.subTest(ji=ji, level=level):
                    self.assertEqual(e.ev("te_pa_case_ministry_term", f), 5.0 * level)
        term = no_comments(block(ACTIONS_VALUES, "te_pa_case_ministry_term"))
        self.assertNotIn("sway", term)
        self.assertIn("add = te_pa_case_ministry_term", no_comments(block(ACTIONS_VALUES, "te_pa_case_chance_part")))

    def test_nothing_for_a_lawful_cartel_a_labor_case_or_enforce_the_orders(self):
        e = Engine()
        for why, make in (("lawful", lambda f: f.values.update(te_pa_cartel_lawful=1)),
                          ("labor case", lambda f: f.vars.update(te_pa_case_labor=1)),
                          ("Enforce the Order", lambda f: f.vars.update(te_pa_case_defy=1))):
            f = firm(60, 20)
            make(f)
            country(50, firms=[f], ministry=9)
            with self.subTest(why=why):
                self.assertEqual(e.ev("te_pa_case_ministry_term", f), 0.0)
        # a lawful cartel's hover says why: the idle line, only with a ministry to speak of
        for level, lawful, want in ((9, 1, 1.0), (0, 1, 0.0), (9, 0, 0.0)):
            f = firm(60, 20)
            f.values["te_pa_cartel_lawful"] = lawful
            country(50, firms=[f], ministry=level)
            with self.subTest(level=level, lawful=lawful):
                self.assertEqual(e.ev("te_pa_case_ministry_idle", f), want)
        # the law's own test, so a charter and the bans read as they do everywhere else
        self.assertIn("te_pa_cartel_lawful = no", no_comments(block(ACTIONS_VALUES, "te_pa_case_ministry_term")))

    def test_shown_and_rolled_differ_only_by_a_secret_regulator(self):
        e = Engine()
        for level in (0, 4, 9):
            for reg_known in (0, 1):
                f = firm(60, 30, 40, reg_known=reg_known)
                country(30, firms=[f], ministry=level)
                rolled = e.ev("te_pa_case_chance_value", f)
                shown = e.ev("te_pa_case_chance_shown_value", f)
                with self.subTest(level=level, reg_known=reg_known):
                    self.assertEqual(rolled, expected(60, 30, 40, 30, 0, ministry=level))
                    self.assertEqual(shown, expected(60, 30, 40, 30, 0, reg_seen=bool(reg_known), ministry=level))
                    if reg_known:
                        self.assertEqual(shown, rolled)

    def test_the_labor_case_table(self):
        """A labor case at Connections 20 and 60, the court half and fully independent, the Ministry of Labor at 0,
        2, 4 and its most (9), under each form; with no ministry, the old chance."""
        table = {  # (Connections, Judicial Independence): per level 0, 2, 4, 9: (Pro-Labor, Pro-Capital)
            (20, 50): ((47, 47), (57, 37), (67, 27), (92, 5)),
            (60, 50): ((41, 41), (51, 31), (61, 21), (86, 5)),
            (20, 100): ((50, 50), (60, 40), (70, 30), (95, 5)),
            (60, 100): ((50, 50), (60, 40), (70, 30), (95, 5)),
        }
        for (conn, ji), row in table.items():
            for level, pair in zip((0, 2, 4, 9), row):
                for law, want in zip((self.PRO_LABOR, self.PRO_CAPITAL), pair):
                    f = firm(100, conn, te_pa_case_labor=1, te_pa_case_end=12)
                    country(ji, firms=[f], labor_ministry=level, laws=[law])
                    with self.subTest(conn=conn, ji=ji, level=level, law=law):
                        self.assertEqual(Engine().ev("te_pa_case_chance_value", f), want)
                # no ministry (No Ministry of Labor reads 0 levels and neither law): the old chance
                f = firm(100, conn, te_pa_case_labor=1)
                country(ji, firms=[f], labor_ministry=level, laws=["law_no_ministry_of_labor"])
                with self.subTest(conn=conn, ji=ji, level=level, law="none"):
                    self.assertEqual(Engine().ev("te_pa_case_chance_value", f), row[0][0])

    def test_the_labor_ministry_by_its_law_and_only_in_a_labor_case(self):
        e = Engine()
        for ji in (0, 50, 100):
            for law, sign in ((self.PRO_LABOR, 1), (self.PRO_CAPITAL, -1), ("law_no_ministry_of_labor", 0)):
                f = firm(60, 20, te_pa_case_labor=1)
                country(ji, firms=[f], labor_ministry=4, laws=[law])
                with self.subTest(ji=ji, law=law):
                    self.assertEqual(e.ev("te_pa_case_labor_ministry_term", f), 20.0 * sign)
        for why, mark in (("cartel suit", {}), ("Enforce the Order", {"te_pa_case_defy": 1})):
            for law in (self.PRO_LABOR, self.PRO_CAPITAL):
                f = firm(60, 20, **mark)
                country(50, firms=[f], labor_ministry=9, laws=[law], ministry=0)
                with self.subTest(why=why, law=law):
                    self.assertEqual(e.ev("te_pa_case_labor_ministry_term", f), 0.0)
        # Enforce the Order's case takes neither ministry
        f = firm(60, 20, te_pa_case_defy=1)
        country(50, firms=[f], labor_ministry=9, laws=[self.PRO_LABOR], ministry=9)
        self.assertEqual(e.ev("te_pa_case_chance_value", f), expected(50, 20, 0, 50, 0))
        term = no_comments(block(ACTIONS_VALUES, "te_pa_case_labor_ministry_term"))
        self.assertNotIn("sway", term)
        self.assertIn("var:te_pa_case_labor ?= 1", term)
        self.assertIn("add = te_pa_case_labor_ministry_term",
                      no_comments(block(ACTIONS_VALUES, "te_pa_case_chance_part")))
        # the ledger's line 72 prints the shown chance after the case's mark is set, so the term is in it
        begin = no_comments(block("common/scripted_effects/te_pa_workforce_effects.txt", "te_pa_expose_sb"))
        self.assertLess(begin.index("name = te_pa_case_labor value = 1"), begin.index("te_pa_case_chance_shown_value"))


class ConnectionsTest(unittest.TestCase):
    """pa5 (the owner, 2026-12-01: "if we want to reduce it, I think the right approach would be to make certain laws
    make firm connections count for more"): country_firm_connections_in_court_mult, carried by five laws, weighs the
    Connections part of the firm's influence in every kind of case, before the court's share, in the figure shown and
    the roll alike; held to 0 to 1 (never more than double). A captured regulator's part and the pressure are not
    weighed. The tables are the PR's "Intended balance"."""

    NEOCAM = "law_neocameralism"

    def test_the_laws_carry_it(self):
        self.assertEqual(CONN_WEIGHTS, {"law_neocameralism": 1.0, "law_contracted_administration": 0.5,
                                        "law_oligarchy": 0.5, "law_wealth_voting": 0.25,
                                        "law_hereditary_bureaucrats": 0.25})
        # a variant carries what its parent does
        for variant, parent in CONN_VARIANTS.items():
            self.assertEqual(carried("common/laws/*.txt", variant, CONN_FIELD), CONN_WEIGHTS[parent], variant)
        # considered and left out (the system doc says why)
        for law in ("law_corporate_state", "law_unregulated_donations"):
            self.assertEqual(carried("common/laws/*.txt", law, CONN_FIELD), 0.0)
        # the vanilla laws through INJECT, never REPLACE; the mod's own inline
        for path in (ROOT / "common/laws").glob("*.txt"):
            body = no_comments(path.read_text(encoding="utf-8-sig"))
            for m in re.finditer(r"(?m)^REPLACE:(\w+) = \{", body):
                self.assertNotIn(m.group(1), CONN_WEIGHTS, path.name)
        laws = (ROOT / "common/laws/extra_laws.txt").read_text(encoding="utf-8-sig")
        for law in ("law_oligarchy", "law_wealth_voting"):
            self.assertIn(f"INJECT:{law} = {{", laws)
        self.assertIn("INJECT:law_hereditary_bureaucrats = {",
                      (ROOT / "common/laws/modified.txt").read_text(encoding="utf-8-sig"))

    def test_the_three_types_are_registered_and_named(self):
        types = (ROOT / "common/modifier_type_definitions/te_pa_court_modifier_types.txt").read_text(
            encoding="utf-8-sig")
        loc, _ = long_tooltip_audit.load_mod_loc(ROOT)
        for field, percent, color in ((CARTEL_FIELD, False, "good"), (LABOR_FIELD, False, "good"),
                                      (CONN_FIELD, True, "bad")):
            body = types[types.index(f"\n{field} = {{"):]
            body = body[:body.index("\n}")]
            with self.subTest(field=field):
                self.assertIn("script_only = yes", body)
                self.assertIn(f"color = {color}", body)
                self.assertEqual("percent = yes" in body, percent)
                self.assertIn(field, loc)
                self.assertIn(f"{field}_desc", loc)
        self.assertIn("the Law Forbids", loc[CARTEL_FIELD].value)
        self.assertIn("forbids", loc[f"{CARTEL_FIELD}_desc"].value)
        self.assertIn("double", loc[f"{CONN_FIELD}_desc"].value)

    def test_the_weight_is_held_to_0_to_1(self):
        e = Engine()
        self.assertEqual(e.VALUES["te_pa_case_conn_weight_max"], "1")
        for laws, mult, want in (((), None, 1.0), (("law_wealth_voting",), None, 1.25),
                                 (("law_oligarchy", "law_hereditary_bureaucrats"), None, 1.75),
                                 ((self.NEOCAM,), None, 2.0), ((self.NEOCAM, "law_oligarchy"), None, 2.0),
                                 ((), -0.5, 1.0), ((), 3.0, 2.0)):
            f = firm(60, 40)
            country(50, firms=[f], laws=laws, conn_mult=mult)
            with self.subTest(laws=laws, mult=mult):
                self.assertEqual(e.ev("te_pa_case_conn_weight_value", f), want)

    def test_it_weighs_the_connections_alone_in_every_kind_of_case(self):
        """The regulator's part and the pressure are not weighed; the shown and rolled figures weigh alike."""
        e = Engine()
        for mark in ({}, {"te_pa_case_labor": 1}, {"te_pa_case_defy": 1}):
            for weight_laws, w in (((), 1.0), ((self.NEOCAM,), 2.0), (("law_contracted_administration",), 1.5)):
                f = firm(60, 40, 30, reg_known=0, te_pa_case_press_sum=1200, te_pa_case_press_n=12, **mark)
                country(30, firms=[f], laws=weight_laws)
                with self.subTest(mark=mark, laws=weight_laws):
                    self.assertAlmostEqual(e.ev("te_pa_case_influence_term", f), -0.3 * (40 * w + 30) * 0.7)
                    self.assertAlmostEqual(e.ev("te_pa_case_influence_shown_term", f), -0.3 * 40 * w * 0.7)
                    rolled, shown = e.ev("te_pa_case_chance_value", f), e.ev("te_pa_case_chance_shown_value", f)
                    if not mark:
                        self.assertEqual(rolled, expected(60, 40, 30, 30, 100, conn_weight=w))
                        self.assertEqual(shown, expected(60, 40, 30, 30, 100, reg_seen=False, conn_weight=w))
                        self.assertAlmostEqual(e.ev("te_pa_case_press_term", f), 20 * 0.7)
        for name in ("te_pa_case_influence_term", "te_pa_case_influence_shown_term"):
            body = no_comments(block(ACTIONS_VALUES, name))
            with self.subTest(value=name):
                # the weight sits on the Connections, before the regulator's part is added
                self.assertLess(body.index("multiply = te_pa_case_conn_weight_value"), body.index("add = {"))
        self.assertNotIn("conn_weight", no_comments(block(ACTIONS_VALUES, "te_pa_case_press_term")))

    def test_neocameralism_at_nine_levels(self):
        """The suit table at nine levels of the Ministry of Consumer Protection, without and with Neocameralism
        (Connections count double): (no pressure, Heavy Pressure held throughout)."""
        table = {  # (strength, Connections, Judicial Independence): (without, with)
            (40, 20, 50): ((87, 95), (84, 95)), (40, 60, 50): ((81, 95), (72, 92)),
            (40, 20, 100): ((90, 90), (90, 90)), (40, 60, 100): ((90, 90), (90, 90)),
            (60, 20, 50): ((95, 95), (94, 95)), (60, 60, 50): ((91, 95), (82, 95)),
            (60, 20, 100): ((95, 95), (95, 95)), (60, 60, 100): ((95, 95), (95, 95)),
            (80, 20, 50): ((95, 95), (95, 95)), (80, 60, 50): ((95, 95), (92, 95)),
            (80, 20, 100): ((95, 95), (95, 95)), (80, 60, 100): ((95, 95), (95, 95)),
        }
        for (cartel, conn, ji), pair in table.items():
            for laws, want in zip(((), (self.NEOCAM,)), pair):
                for avg, chance in zip((0, 200), want):
                    f = firm(cartel, conn, te_pa_case_press_sum=avg * 12, te_pa_case_press_n=12)
                    country(ji, firms=[f], ministry=9, laws=laws)
                    with self.subTest(cartel=cartel, conn=conn, ji=ji, laws=laws, avg=avg):
                        self.assertEqual(Engine().ev("te_pa_case_chance_value", f), chance)

    def test_the_worked_case(self):
        """Strength 60, the ministry at nine levels, no pressure: Connections 60 and 80, the courts half and not at all
        independent, without and with Neocameralism (the coordinator's figures to the owner, 2026-12-01)."""
        for (conn, ji), (without, with_) in {(60, 50): (91, 82), (60, 0): (82, 64),
                                             (80, 50): (88, 76), (80, 0): (76, 52)}.items():
            for laws, want in (((), without), ((self.NEOCAM,), with_)):
                f = firm(60, conn)
                country(ji, firms=[f], ministry=9, laws=laws)
                with self.subTest(conn=conn, ji=ji, laws=laws):
                    self.assertEqual(Engine().ev("te_pa_case_chance_value", f), want)

    def test_the_breakdown_says_so(self):
        loc, _ = long_tooltip_audit.load_mod_loc(ROOT)
        terms = loc["te_pa_aw_case_terms"].value
        self.assertIn("ScriptValue('te_pa_page_case_conn_weight'), '(CFixedPoint)0' ), 'te_pa_aw_case_conn_weight'",
                      terms)
        self.assertLess(terms.index("te_pa_page_case_influence"), terms.index("te_pa_aw_case_conn_weight"))
        self.assertIn("'te_pa_mv_case_conn_weight_line'", loc["te_pa_answer_suit_grant_tt"].value)
        self.assertIn("'te_pa_det_case_conn_weight'", loc["te_pa_det_case_labor_tt"].value)
        for key in ("te_pa_aw_case_conn_weight", "te_pa_mv_case_conn_weight_line", "te_pa_det_case_conn_weight"):
            with self.subTest(key=key):
                self.assertIn("|%0]#! more under", loc[key].value)
        e = Engine()
        f = firm(60, 40)
        c = country(50, firms=[f], laws=("law_oligarchy",))
        row = Scope("container", te_pa_r_firm=f)
        self.assertEqual(e.ev("te_pa_page_case_conn_weight", row), 0.5)
        self.assertEqual(e.ev("te_pa_court_conn_extra", c), 0.5)
        self.assertEqual(e.ev("te_pa_page_case_conn_weight", Scope("container")), 0.0)

    def test_the_self_checks(self):
        """court_cartel_ministry and court_labor_ministry: the sum against the carrier's size times the level read;
        only from 2 levels (at 1 a line that does not scale reads the same); the literal 5 is the carriers'."""
        e = Engine()
        for level in (2, 5, 9):
            c = country(50, ministry=level, labor_ministry=level, laws=("law_pro_capital_ministry_of_labor",))
            with self.subTest(level=level):
                self.assertEqual(e.ev("te_pa_sc_court_cartel_gap", c), 0.0)
                self.assertEqual(e.ev("te_pa_sc_court_labor_gap", c), 0.0)
                c.values[f"modifier:{CARTEL_FIELD}"] = CARTEL_SIZE         # not scaled by the level
                self.assertNotEqual(e.ev("te_pa_sc_court_cartel_gap", c), 0.0)
                c.values[f"modifier:{LABOR_FIELD}"] = 0                    # not reaching the sum
                self.assertNotEqual(e.ev("te_pa_sc_court_labor_gap", c), 0.0)
        for name in ("te_pa_sc_court_cartel_gap", "te_pa_sc_court_labor_gap"):
            sizes = [float(x) for x in re.findall(r"multiply = (\S+)", no_comments(block(ACTIONS_VALUES, name)))]
            self.assertTrue(sizes and all(s == CARTEL_SIZE == abs(LABOR_SIZES["law_pro_capital_ministry_of_labor"])
                                          for s in sizes), name)
        monthly = no_comments(block("common/scripted_effects/te_pa_debug_effects.txt", "te_pa_debug_monthly"))
        for check, level in (("court_cartel_ministry", "te_pa_consumer_ministry_level >= 2"),
                             ("court_labor_ministry", "te_pa_labor_ministry_level >= 2")):
            with self.subTest(check=check):
                self.assertIn(f"TE_SELF_CHECK OK {check}", monthly)
                self.assertIn(f"TE_SELF_CHECK BROKEN {check}", monthly)
                self.assertIn(level, monthly)
        playtest = text("docs/testing/private-actors-playtest.md")
        for check in ("court_cartel_ministry", "court_labor_ministry"):
            self.assertIn(f"`{check}`", playtest[:playtest.index("## An observer run")])


class PressureTest(unittest.TestCase):
    def month(self, e, f):
        """One month of a running case: te_pa_case_monthly, its tally (the verdict's dispatch and the row's sync are
        not run here)."""
        e.skip = {"te_pa_case_verdict", "te_pa_labor_case_verdict", "te_pa_pr_defy_verdict", "te_pa_row_sync"}
        e.run(e.EFFECTS["te_pa_case_monthly"], f)

    def set_level(self, e, f, level):
        e.run(e.substitute(e.EFFECTS["te_pa_case_press_set"], {"LEVEL": str(level)}), f)

    def test_pressure_is_the_average_over_the_cases_months(self):
        # Heavy Pressure from the start (chosen the day the suit was brought), or held through the last month only
        # (chosen during the eleventh, which counts at its own lowest level): the whole case's average, or a twelfth.
        for last_only, want in ((True, 200 / 12), (False, 200.0)):
            e = Engine(te_history_month_index=0)
            f = firm(76, 0, te_pa_case_end=12, te_pa_case_press_sum=0, te_pa_case_press_n=0,
                     te_pa_case_press_floor=0, te_pa_case_press_fresh=1)
            c = country(0, firms=[f])
            if not last_only:
                self.set_level(e, f, 2)
            del f.vars["te_pa_case_press_fresh"]    # the day passes
            for m in range(1, 13):
                e.overrides["te_history_month_index"] = m
                self.month(e, f)
                if m == 10 and last_only:
                    self.set_level(e, f, 2)
            del f.vars["te_pa_case_end"]     # the verdict takes the mark first
            with self.subTest(last_only=last_only):
                self.assertAlmostEqual(e.ev("te_pa_case_press_avg_value", f), want)
                self.assertAlmostEqual(e.ev("te_pa_case_press_term", f), want / 100 * 20)
            self.assertIs(f.owner, c)

    def test_a_month_counts_at_the_lowest_level_held_through_it(self):
        """Review of 2026-11-29: Heavy Pressure set the day before the pulse and dropped the day after, every month,
        was tallied as Heavy held throughout while it cost two days a month. Each month now credits the lowest level
        held since the last tally (te_pa_case_press_floor)."""
        def case(*months):
            e = Engine(te_history_month_index=0)
            f = firm(76, 0, te_pa_case_end=12, te_pa_case_press_sum=0, te_pa_case_press_n=0, te_pa_case_press_floor=0)
            country(0, firms=[f])
            for m, (before, after) in enumerate(months, 1):
                e.overrides["te_history_month_index"] = m
                if before is not None:
                    self.set_level(e, f, before)
                self.month(e, f)
                if after is not None:
                    self.set_level(e, f, after)
            return f.vars["te_pa_case_press_sum"]
        # Heavy the day before each pulse, none the day after: nothing credited
        self.assertEqual(case((2, 0), (2, 0), (2, 0)), 0.0)
        # Heavy chosen just after the first tally, so during the second month, and held: the second month counts at
        # the none it began with, the third and fourth at Heavy
        self.assertEqual(case((None, 2), (None, None), (None, None), (None, None)), 400.0)
        # the same, lowered to Pressure during the fourth month: that month counts at Pressure
        self.assertEqual(case((None, 2), (None, None), (None, None), (1, None)), 300.0)
        # Pressure chosen during the second month, raised to Heavy during the third: the second counts at none, the
        # third at Pressure, the fourth at Heavy
        self.assertEqual(case((None, 1), (None, None), (2, None), (None, None)), 0.0 + 0.0 + 100.0 + 200.0)
        tally = no_comments(block(ACTIONS_EFFECTS, "te_pa_case_monthly"))
        self.assertIn("add = te_pa_case_press_floor_auth_value", tally)
        self.assertNotIn("add = te_pa_case_press_auth_value", tally)
        self.assertLess(tally.index("te_pa_case_press_floor_auth_value"),
                        tally.index("name = te_pa_case_press_floor value = te_pa_case_press_level_value"))

    def test_a_level_chosen_the_day_the_suit_is_brought_counts_from_its_start(self):
        """The suit opens at No Pressure with a floor of 0 and a day's mark (te_pa_case_press_fresh): a level chosen
        that day is held from the start, so the first month counts at it; chosen later, from the next tally."""
        begin = no_comments(block(ACTIONS_EFFECTS, "te_pa_case_begin"))
        self.assertIn("set_variable = { name = te_pa_case_press_floor value = 0 }", begin)
        self.assertIn("set_variable = { name = te_pa_case_press_fresh value = 1 days = 1 }", begin)
        for fresh, want in ((True, 200.0), (False, 0.0)):
            e = Engine(te_history_month_index=0)
            f = firm(76, 0, te_pa_case_end=12, te_pa_case_press_sum=0, te_pa_case_press_n=0, te_pa_case_press_floor=0,
                     **({"te_pa_case_press_fresh": 1} if fresh else {}))
            country(0, firms=[f])
            self.set_level(e, f, 2)
            f.vars.pop("te_pa_case_press_fresh", None)
            e.overrides["te_history_month_index"] = 1
            self.month(e, f)
            with self.subTest(fresh=fresh):
                self.assertEqual(f.vars["te_pa_case_press_sum"], want)
        # the hovers that explain pressure say both
        loc, _ = long_tooltip_audit.load_mod_loc(ROOT)
        for key in ("te_pa_press_on_does_tt", "te_pa_press_heavy_does_tt"):
            with self.subTest(key=key):
                self.assertIn("Each month counts at the lowest level held through it", loc[key].value)
                self.assertIn("if chosen the day the suit is brought", loc[key].value)
        self.assertIn("each month at the lowest level held through it", loc["te_pa_press_none_does_tt"].value)
        self.assertIn("A month counts at the lowest pressure held through it", loc["te_pa_aw_case_odds_tt"].value)

    def test_the_figure_banked_and_what_more_could_add(self):
        e = Engine(te_history_month_index=6)
        f = firm(76, 0, te_pa_case_end=12, te_pa_case_press_sum=600, te_pa_case_press_n=6)  # Pressure six months
        country(0, firms=[f])
        self.assertAlmostEqual(e.ev("te_pa_case_press_avg_value", f), 50.0)
        # dropped to none this month: the next tally credits nothing whatever is chosen now, the five after it Heavy
        self.assertAlmostEqual(e.ev("te_pa_case_press_more_term", f), 200 * 5 / 12 / 100 * 20)
        # Pressure held through this month so far: the next tally can credit that much, not Heavy
        f.vars.update(te_pa_case_press=1, te_pa_case_press_floor=1)
        self.assertAlmostEqual(e.ev("te_pa_case_press_more_term", f), (100 + 200 * 5) / 12 / 100 * 20)
        # before the suit: nothing banked, up to Heavy Pressure's full points more
        fresh = firm(40, 0)
        country(0, firms=[fresh])
        self.assertEqual(e.ev("te_pa_case_press_term", fresh), 0.0)
        self.assertAlmostEqual(e.ev("te_pa_case_press_more_term", fresh), 40.0)
        # pa5: no more than the room below the ceiling of 95. A cartel at 76 with no Connections stands at 63 before
        # pressure, so Heavy Pressure's 40 can add 32 (it said 40 before, of which 8 the ceiling took); with the
        # pressure banked above, what is left of the room
        strong = firm(76, 0)
        country(0, firms=[strong])
        self.assertAlmostEqual(e.ev("te_pa_case_press_more_term", strong), 32.0)
        banked = firm(76, 0, te_pa_case_end=12, te_pa_case_press_sum=1200, te_pa_case_press_n=6)  # Heavy six months
        country(0, firms=[banked])
        self.assertAlmostEqual(e.ev("te_pa_case_press_term", banked), 20.0)
        self.assertAlmostEqual(e.ev("te_pa_case_press_more_term", banked), 12.0)     # not the 16.7 uncapped
        # a sure case, at the ceiling before any pressure (the ministry at 9 levels): nothing more
        sure = firm(76, 0)
        country(0, firms=[sure], ministry=9)
        self.assertEqual(e.ev("te_pa_case_press_more_term", sure), 0.0)

    def test_the_tally_runs_before_any_verdict(self):
        monthly = no_comments(block(ACTIONS_EFFECTS, "te_pa_case_monthly"))
        tally = monthly.index("set_variable = { name = te_pa_case_press_sum value = 0 }")
        for verdict in ("te_pa_labor_case_verdict = yes", "te_pa_pr_defy_verdict = yes", "te_pa_case_verdict = yes"):
            self.assertLess(tally, monthly.index(verdict))
        self.assertIn("te_pa_case_pressable = yes", monthly[:tally])

    def test_a_case_with_nothing_to_rule_on_is_not_pressed(self):
        """A cartel ended, made lawful or shielded by National Champion Exemption during the case leaves the verdict
        nothing to rule on (te_pa_case_verdict, dismissed): the case is no longer pressed, so it costs nothing and
        tallies nothing, since the cartel's card, which holds the buttons, may be gone with the cartel."""
        for why, make in (("running", lambda f: None),
                          ("cartel ended", lambda f: f.vars.update(te_pa_cartel=0)),
                          ("made lawful", lambda f: f.values.update(te_pa_cartel_lawful=1)),
                          ("shielded", lambda f: f.values.update(te_pa_cartel_immune=1))):
            e = Engine()
            f = firm(te_pa_case_end=10, te_pa_case_press=2)
            make(f)
            c = country(50, authority=500, firms=[f])
            running = why == "running"
            with self.subTest(why=why):
                self.assertEqual(e.one("te_pa_case_pressable", "=", "yes", f), running)
                self.assertEqual(e.ev("te_pa_press_total_value", c), 200.0 if running else 0.0)
        pressable = no_comments(block(ACTIONS_TRIGGERS, "te_pa_case_pressable"))
        for call in ("te_pa_holds_proven_cartel = yes", "te_pa_cartel_lawful = no", "te_pa_cartel_immune = no"):
            self.assertIn(call, pressable)
        # the verdict's own test of the same three, so the two cannot drift apart
        verdict = no_comments(block(ACTIONS_EFFECTS, "te_pa_case_verdict"))
        for call in ("te_pa_holds_proven_cartel = yes", "te_pa_cartel_lawful = no", "te_pa_cartel_immune = no"):
            self.assertIn(call, verdict)

    def test_the_modifier_is_the_sum_over_running_suits_from_one_refresh_site(self):
        sites = []
        for folder in ("common", "events"):
            for path in (ROOT / folder).rglob("*.txt"):
                body = path.read_text(encoding="utf-8-sig")
                sites += [path.name for _ in re.finditer(r"add_modifier = \{\s*name = te_pa_suit_pressure\b", body)]
        self.assertEqual(sites, ["te_pa_actions_effects.txt"])
        refresh = no_comments(block(ACTIONS_EFFECTS, "te_pa_press_refresh"))
        remove = "remove_modifier_if_exists_effect = { MODIFIER = te_pa_suit_pressure }"
        self.assertIn("add_modifier = { name = te_pa_suit_pressure multiplier = var:te_pa_press_total }", refresh)
        self.assertLess(refresh.index("set_variable = { name = te_pa_press_total value = te_pa_press_total_value }"),
                        refresh.index(remove))
        self.assertLess(refresh.index(remove), refresh.index("add_modifier"))
        # no bare removal: one on a country without the modifier logs a line a call, every month
        self.assertNotIn("remove_modifier = te_pa_suit_pressure", no_comments(text(ACTIONS_EFFECTS)))
        self.assertIn("this = root", refresh)   # a multiplier resolves against ROOT
        self.assertNotIn("remove_variable = te_pa_press_total", text(ACTIONS_EFFECTS))
        modifier = no_comments(block(MODIFIERS, "te_pa_suit_pressure"))
        self.assertIn("country_authority_cost_add = 1", modifier)
        self.assertNotIn("country_authority_add", modifier)
        # the multiplier: every running cartel suit's authority, and only theirs
        e = Engine()
        firms = [firm(te_pa_case_end=10, te_pa_case_press=2), firm(te_pa_case_end=10, te_pa_case_press=1),
                 firm(te_pa_case_end=10), firm(te_pa_case_press=2),
                 firm(te_pa_case_end=10, te_pa_case_press=2, te_pa_case_labor=1)]
        c = country(50, firms=firms)
        self.assertEqual(e.ev("te_pa_press_total_value", c), 300.0)
        # the refresh applies it, and removes it once nothing is pressed
        e.overrides["te_pa_on"] = 1
        refresh_pairs = [p for p in e.EFFECTS["te_pa_press_refresh"]]
        e.run(self._rooted(refresh_pairs), c)
        self.assertEqual(e.modifiers, {(id(c), "te_pa_suit_pressure"): 300.0})
        for f in firms:
            f.vars.pop("te_pa_case_press", None)
        e.run(self._rooted(refresh_pairs), c)
        self.assertEqual(e.modifiers, {})

    @staticmethod
    def _rooted(pairs):
        """The refresh with `this = root` read as true: the evaluator has no ROOT."""
        def strip(node):
            if not isinstance(node, list):
                return node
            return [(k, o, strip(a)) for k, o, a in node if not (k == "this" and a == "root")]
        return strip(pairs)

    def test_it_is_refreshed_where_a_level_changes_a_case_ends_a_firm_goes_and_the_rule_goes_off(self):
        self.assertIn("te_pa_press_refresh = yes", block(ACTIONS_EFFECTS, "te_pa_cmd_press"))
        self.assertIn("te_pa_press_refresh = yes", block(ACTIONS_EFFECTS, "te_pa_press_month"))
        self.assertIn("te_pa_press_refresh = yes", block(ACTIONS_EFFECTS, "te_pa_case_press_end"))
        self.assertIn("remove_modifier_if_exists_effect = { MODIFIER = te_pa_suit_pressure }",
                      block("common/scripted_effects/te_pa_core_effects.txt", "te_pa_teardown"))
        monthly = self.monthly()
        self.assertLess(monthly.index("te_pa_quarter = yes"), monthly.index("te_pa_press_month = yes"))

    @staticmethod
    def monthly():
        core = no_comments(text("common/scripted_effects/te_pa_core_effects.txt"))
        start = core.index("\nte_pa_monthly = {")
        return core[start:core.index("\n}", start)]

    def test_the_pulse_applies_one_copy(self):
        """Review of 2026-11-29: a case's end inside the monthly pulse refreshed the modifier, and te_pa_press_month
        refreshed it again in the same effect; the second remove cannot see the first add, so a country with two
        suits, one at its verdict and the other pressed, kept two copies. The pulse marks itself
        (te_pa_press_in_pulse) and refreshes once, at its end."""
        monthly = self.monthly()
        mark = monthly.index("set_variable = { name = te_pa_press_in_pulse value = 1 }")
        self.assertLess(mark, monthly.index("te_pa_case_monthly = yes"))
        self.assertLess(mark, monthly.index("te_pa_quarter = yes"))
        self.assertEqual(monthly.count("te_pa_press_month = yes"), 1)
        after = monthly[monthly.index("te_pa_press_month = yes"):]
        self.assertTrue(after.split("\n", 1)[1].strip().startswith("remove_variable = te_pa_press_in_pulse"))
        end = no_comments(block(ACTIONS_EFFECTS, "te_pa_case_press_end"))
        self.assertRegex(end, r"limit = \{ NOT = \{ has_variable = te_pa_press_in_pulse \} \}\s*te_pa_press_refresh = yes")
        # the pulse in the evaluator: two pressed suits, one ruled on in the walk, then the month's step
        for in_pulse, adds in ((True, 1), (False, 2)):
            e = Engine(te_history_month_index=10)
            ending = firm(te_pa_case_press=2, te_pa_case_press_sum=400, te_pa_case_press_n=2, te_pa_case_press_floor=2)
            other = firm(te_pa_case_end=20, te_pa_case_press=1, te_pa_case_press_floor=1)
            c = country(50, authority=500, firms=[ending, other])
            e.root = c
            e.overrides.update(te_pa_on=1, is_ai=0)
            e.saved["te_pa_home"] = c
            if in_pulse:
                c.vars["te_pa_press_in_pulse"] = 1
            e.run(e.EFFECTS["te_pa_case_press_end"], ending)
            e.run(e.EFFECTS["te_pa_press_month"], c)
            with self.subTest(in_pulse=in_pulse):
                self.assertEqual(len(e.adds), adds)
                self.assertEqual(e.modifiers, {(id(c), "te_pa_suit_pressure"): 100.0})
        # the other callers run one refresh in an effect of their own: the button, and a firm cleared
        self.assertEqual(no_comments(block(ACTIONS_EFFECTS, "te_pa_cmd_press")).count("te_pa_press_refresh"), 1)
        self.assertEqual(no_comments(block(ACTIONS_EFFECTS, "te_pa_actions_clear")).count("te_pa_case_press_end"), 1)
        # nothing happens where ROOT is not the country (a treaty article's removal): the month's refresh corrects it
        e = Engine()
        f = firm(te_pa_case_end=20, te_pa_case_press=2)
        c = country(50, firms=[f])
        e.overrides["te_pa_on"] = 1
        e.modifiers[(id(c), "te_pa_suit_pressure")] = 300.0
        c.vars["te_pa_press_total"] = 300.0
        e.run(e.EFFECTS["te_pa_press_refresh"], c)          # e.root is None: not this country
        self.assertEqual(e.modifiers, {(id(c), "te_pa_suit_pressure"): 300.0})
        self.assertEqual(c.vars["te_pa_press_total"], 300.0)

    def test_the_press_step_runs_after_every_step_that_can_open_or_close_a_case(self):
        """Review of 2026-11-29: te_pa_press_month ran before te_pa_move_monthly, so a suit an AI government granted
        from a petition went unpressed for its first month."""
        monthly = self.monthly()
        press = monthly.index("te_pa_press_month = yes")
        for step in ("te_pa_case_monthly = yes", "te_pa_quarter = yes", "te_pa_move_monthly = yes",
                     "te_pa_move_settle = yes", "has_variable = te_pa_move_firm", "te_pa_pr_monthly = yes"):
            with self.subTest(step=step):
                self.assertLess(monthly.index(step), press)

    def test_every_way_a_case_ends_clears_its_pressure(self):
        end = no_comments(block(ACTIONS_EFFECTS, "te_pa_case_press_end"))
        for var in ("te_pa_case_press", "te_pa_case_press_sum", "te_pa_case_press_n"):
            self.assertIn(f"te_pa_drop = {{ VAR = {var} }}", end)
        for rel, name in ((ACTIONS_EFFECTS, "te_pa_case_verdict"), (ACTIONS_EFFECTS, "te_pa_actions_clear"),
                          ("common/scripted_effects/te_pa_workforce_effects.txt", "te_pa_labor_case_verdict"),
                          ("common/scripted_effects/te_pa_protect_effects.txt", "te_pa_pr_defy_verdict")):
            with self.subTest(end=name):
                self.assertIn("te_pa_case_press_end = yes", block(rel, name))
        # the cartel's verdict: after the roll in the branch that rules, and in the one that leaves nothing to rule on
        verdict = no_comments(block(ACTIONS_EFFECTS, "te_pa_case_verdict"))
        self.assertEqual(verdict.count("te_pa_case_press_end = yes"), 2)
        self.assertLess(verdict.index("chance = te_pa_case_chance_value"),
                        verdict.index("te_pa_case_press_end = yes"))
        # a firm cleared with a case running: its pressure goes with it
        e = Engine()
        f = firm(te_pa_case_end=10, te_pa_case_press=2, te_pa_case_press_sum=400, te_pa_case_press_n=2)
        c = country(50, firms=[f])
        e.saved["te_pa_home"] = c
        e.overrides["te_pa_on"] = 0
        e.run(e.EFFECTS["te_pa_case_press_end"], f)
        self.assertFalse({"te_pa_case_press", "te_pa_case_press_sum", "te_pa_case_press_n"} & set(f.vars))

    def test_a_case_opens_with_an_empty_tally(self):
        begin = no_comments(block(ACTIONS_EFFECTS, "te_pa_case_begin"))
        self.assertIn("set_variable = { name = te_pa_case_press_sum value = 0 }", begin)
        self.assertIn("set_variable = { name = te_pa_case_press_n value = 0 }", begin)
        self.assertIn("te_pa_drop = { VAR = te_pa_case_press }", begin)
        self.assertLess(begin.index("te_pa_case_press_n value = 0"), begin.index("te_pa_case_chance_shown_value"))

    def ai_month(self, authority, levels, ji=50, firms_out=None, ministry=0, cartel=76.0):
        """An AI government's month over its running suits at these levels, with this much free authority."""
        e = Engine()
        firms = [firm(cartel, te_pa_case_end=10, **({"te_pa_case_press": lv} if lv else {})) for lv in levels]
        c = country(ji, authority=authority, firms=firms, ministry=ministry)
        e.overrides.update(is_ai=1, te_pa_on=0)
        e.run(e.EFFECTS["te_pa_press_month"], c)
        if firms_out is not None:
            firms_out.extend(firms)
        return [int(f.vars.get("te_pa_case_press", 0)) for f in firms]

    def test_the_ai_presses_only_where_a_level_buys_something(self):
        """Review of 2026-11-29: at Judicial Independence 100 an AI government spent up to 200 authority a suit for
        +0. A level buys nothing while Heavy Pressure kept from the start would add less than
        te_pa_suit_press_worth (half a point) at its courts' share."""
        self.assertEqual(Engine().VALUES["te_pa_suit_press_worth"], "0.5")
        for ji, authority, levels, want in (
                (100, 500, [0], [0]), (100, 500, [2], [0]), (99, 500, [1], [0]),   # Heavy: 0.4 points, none
                (98, 500, [0], [2]),                    # Heavy 0.8 points: worth it, and affordable
                (98, 150, [0], [0]), (98, 50, [1], [0]),    # Pressure alone 0.4 points: never Pressure alone
                (98, 150, [1], [2]),                    # at Pressure, Heavy is 100 more: affordable
                (90, 150, [0], [1]),                    # Pressure 2 points
                (50, 500, [0], [2])):
            with self.subTest(ji=ji, authority=authority, levels=levels):
                self.assertEqual(self.ai_month(authority, levels, ji=ji), want)
        # the player's buttons say it and stay open
        sguis = text(SGUIS)
        for name, n in (("te_pa_press_on_sgui", 1), ("te_pa_press_heavy_sgui", 2)):
            body = no_comments(block(SGUIS, name))
            with self.subTest(sgui=name):
                self.assertRegex(body, r"limit = \{ te_pa_press_full_%d < te_pa_suit_press_worth \}\s*"
                                       r"custom_tooltip = te_pa_press_buys_nothing_tt" % n)
                is_valid = body[body.index("is_valid"):body.index("effect")]
                self.assertNotIn("te_pa_suit_press_worth", is_valid)
        self.assertIn("te_pa_press_buys_nothing_tt", sguis)

    def test_a_sure_case_is_not_pressed(self):
        """pa5: the Ministry of Consumer Protection can take a strong unlawful cartel's chance to its ceiling of 95
        before any pressure. Pressing such a case buys nothing, so an AI government presses none, and no Heavy
        Pressure where Pressure alone reaches the ceiling (te_pa_case_heavy_buys). A cartel at 76 with Connections 26
        at Judicial Independence 50 stands at 59 before pressure (Pressure kept from the start adds 10, Heavy 20)."""
        for ministry, authority, levels, want in (
                (0, 500, [0], [2]),         # 59: room 36, Heavy buys 20
                (4, 500, [0], [2]),         # 79: room 16, Heavy 16, Pressure 10: Heavy buys 6 more
                (6, 500, [0], [1]),         # 89: room 6, Pressure fills it: Heavy buys nothing more
                (6, 500, [2], [1]),         # ... and an AI case at Heavy steps down to Pressure
                (8, 500, [0], [0]),         # 99 before pressure: a sure case
                (9, 500, [2], [0]), (9, 500, [1], [0]),
                (6, 150, [0], [1]), (4, 150, [0], [1])):     # Heavy unaffordable: Pressure where it buys something
            with self.subTest(ministry=ministry, authority=authority, levels=levels):
                self.assertEqual(self.ai_month(authority, levels, ministry=ministry), want)
        # the figures behind it: the room and what each level buys, in points
        e = Engine()
        f = firm(76, 26, te_pa_case_end=10)
        country(50, firms=[f], ministry=6)
        self.assertAlmostEqual(e.ev("te_pa_case_press_room", f), 95 - (50 + 13 + 30 - 3.9))
        self.assertAlmostEqual(e.ev("te_pa_case_press_buys_1", f), 95 - 89.1)
        self.assertAlmostEqual(e.ev("te_pa_case_press_buys_2", f), 95 - 89.1)
        self.assertFalse(e.one("te_pa_case_heavy_buys", "=", "yes", f))
        # the player's buttons say the same where the AI would not press, and stay open
        for name, call in (("te_pa_press_on_sgui", "te_pa_case_press_buys_1 < te_pa_suit_press_worth"),
                           ("te_pa_press_heavy_sgui", "te_pa_case_heavy_buys = no")):
            body = no_comments(block(SGUIS, name))
            with self.subTest(sgui=name):
                self.assertRegex(body, r"else_if = \{\s*limit = \{\s*scope:te_pa_row \?= \{ var:te_pa_r_firm \?= \{ "
                                       + re.escape(call) + r" \} \}\s*\}\s*custom_tooltip = te_pa_press_at_ceiling_tt")
                is_valid = body[body.index("is_valid"):body.index("effect")]
                self.assertNotIn("buys", is_valid)
        pick = no_comments(block(ACTIONS_EFFECTS, "te_pa_press_ai_pick"))
        self.assertIn("te_pa_case_press_buys_2 < te_pa_suit_press_worth", pick)
        self.assertIn("te_pa_case_heavy_buys = yes", pick)
        self.assertNotIn("is_ai", no_comments(block(ACTIONS_TRIGGERS, "te_pa_case_heavy_buys")))

    def test_a_level_the_ai_chooses_at_the_pulse_counts_for_the_month_it_is_held(self):
        firms = []
        self.assertEqual(self.ai_month(250, [0], firms_out=firms), [2])
        self.assertEqual(firms[0].vars["te_pa_case_press_floor"], 2.0)

    def test_the_ai_presses_only_what_its_authority_carries(self):
        for authority, levels, want in (
                (250, [0], [2]), (150, [0], [1]), (99, [0], [0]),
                (250, [0, 0], [2, 0]), (300, [0, 0], [2, 1]), (400, [0, 0], [2, 2]),
                (0, [2], [2]), (-1, [2], [1]), (-1, [1], [0]), (-150, [2, 2], [1, 1]),
                (100, [1], [2]), (50, [1], [1])):
            with self.subTest(authority=authority, levels=levels):
                self.assertEqual(self.ai_month(authority, levels), want)
        month = no_comments(block(ACTIONS_EFFECTS, "te_pa_press_month"))
        self.assertIn("is_ai = yes", month)
        self.assertIn("te_pa_free_authority", month)
        self.assertRegex(text(ACTIONS_VALUES), r"(?m)^te_pa_free_authority = \{ value = authority \}$")

    def test_a_rise_counts_what_todays_changes_still_owe(self):
        """Review of 2026-11-29: the rise's condition read `authority`, which may not count a change's cost until the
        day passes, so a paused player could raise several suits past what they had. For a day after a change the
        multiplier in force before it is what the free figure takes in (te_pa_press_base)."""
        e = Engine()
        a, b = firm(te_pa_case_end=20), firm(te_pa_case_end=20)
        c = country(50, authority=300, firms=[a, b])     # 300 free, as the figure shows before any change
        e.root = c
        e.overrides["te_pa_on"] = 1
        def rise(f, level):
            self.set_level(e, f, level)
            e.run(e.EFFECTS["te_pa_press_refresh"], c)
        def room(f, level):
            return e.one(f"te_pa_case_press_affordable_{level}", "=", "yes", f)
        self.assertTrue(room(a, 2))
        rise(a, 2)                                         # paused: the figure still shows 300 free
        self.assertEqual(c.vars["te_pa_press_base"], 0.0)
        self.assertEqual(e.ev("te_pa_press_free_now", c), 100.0)
        self.assertFalse(room(b, 2))                       # 200 more would overspend
        self.assertTrue(room(b, 1))                        # 100 more fits
        rise(b, 1)
        self.assertFalse(room(b, 2))
        # lowering one and raising another nets out
        rise(a, 0)
        self.assertTrue(room(b, 2))
        # the day passes: the figure takes in the change, and the multiplier in force is what counts
        del c.vars["te_pa_press_base"]
        c.values["te_pa_free_authority"] = 200.0           # 300 less the 100 now in force
        self.assertEqual(e.ev("te_pa_press_free_now", c), 200.0)
        self.assertTrue(room(b, 2))
        # the condition prints the figure counting today's changes
        loc, _ = long_tooltip_audit.load_mod_loc(ROOT)
        self.assertIn("ScriptValue('te_pa_press_free_now')", loc["te_pa_press_room_tt"].value)
        self.assertIn("counting today's changes", loc["te_pa_press_room_tt"].value)

    def test_a_suit_brought_by_a_petition_is_the_same_suit(self):
        grant = block("common/scripted_effects/te_pa_trust_effects.txt", "te_pa_answer_suit_grant")
        self.assertIn("te_pa_case_begin = yes", grant)
        self.assertIn("te_pa_case_begin = yes", block(ACTIONS_EFFECTS, "te_pa_sa_suit"))


class ResumeTest(unittest.TestCase):
    """Review of 2026-11-29: the rule back on resumed only the pledges (te_pa_resume), so a case whose months ran out
    while the rule was off was ruled on the first pulse back. Off pauses and on resumes: every month index the
    state's actions and the answers to petitions keep moves on by the months off (te_pa_actions_resume)."""

    ON_FIRM = {"te_pa_case_end", "te_pa_inquiry_until", "te_pa_audit_again", "te_pa_suit_immune_until",
               "te_pa_cartel_barred_until", "te_pa_charter_again", "te_pa_suit_again", "te_pa_law_again",
               # issue #2202: a grandfathered charter's ten years, and the month grandfathering last earned its
               # government Favor (te_pa_trust_effects.txt)
               "te_pa_ch_until", "te_pa_ch_fv_month"}
    # Not Now and No (2026-12-17): how long each kind's put-offs are remembered, written through te_pa_nn_actor's
    # KIND (so the stamp search above, which reads literal names, does not see them) and moved with the firm's waits
    PUTOFF = {f"te_pa_putoff_until_{k}" for k in ("charter", "suit", "law", "relief", "protection", "rights")}
    # issue #2202: grandfathering's legitimacy cost (te_pa_trust_effects.txt)
    ON_COUNTRY = {"te_pa_move_last", "te_pa_ch_legit_until"}

    @staticmethod
    def month_values():
        """The script values that stamp a month: they start from the month index or add it."""
        out = {"te_history_month_index"}
        for path in sorted((ROOT / "common/script_values").glob("te_pa_*.txt")):
            body = no_comments(path.read_text(encoding="utf-8-sig"))
            for m in re.finditer(r"(?m)^(te_pa_\w+) = \{(.*?)^\}", body, re.S):
                if re.search(r"(?m)^\t(?:value|add) = te_history_month_index$", m.group(2)):
                    out.add(m.group(1))
        return out

    def test_every_month_stamp_of_the_actions_and_the_answers_is_shifted(self):
        months = self.month_values()
        stamped = set()
        for rel in (ACTIONS_EFFECTS, "common/scripted_effects/te_pa_moves_effects.txt"):
            for name, value in re.findall(r"set_variable = \{ name = (\w+) value = (\w+)", no_comments(text(rel))):
                if value in months:
                    stamped.add(name)
        # a petition's answer: the firm waits te_pa_move_not_now_until or te_pa_move_no_until (Not Now and No,
        # 2026-12-17) before asking again for a charter, a suit or a law
        for rel in ("common/scripted_effects/te_pa_trust_effects.txt", "common/scripted_effects/te_pa_politics_effects.txt"):
            stamped |= {n for n in re.findall(r"set_variable = \{ name = (\w+) value = te_pa_move_(?:not_now|no)_until \}",
                                              no_comments(text(rel)))
                        if n in ("te_pa_charter_again", "te_pa_suit_again", "te_pa_law_again")}
        # issue #2202: a law that forbids monopolies (te_pa_trust_effects.txt's te_pa_ch_ section)
        stamped |= {n for n, v in re.findall(r"set_variable = \{ name = (te_pa_ch_\w+) value = (\w+)",
                                             no_comments(text("common/scripted_effects/te_pa_trust_effects.txt")))
                    if v in months}
        # the privileges spec: the Levy's month, its tenure, is shifted with the grants' (te_pa_pv_resume)
        pv_resume = re.sub(r"\s+", " ", no_comments(block("common/scripted_effects/te_pa_pv_effects.txt",
                                                            "te_pa_pv_resume")))
        self.assertIn("te_pa_month_shift = { VAR = te_pa_levy }", pv_resume)
        self.assertEqual(stamped - {"te_pa_suit_view", "te_pa_levy"}, self.ON_FIRM | self.ON_COUNTRY)
        body = no_comments(block(ACTIONS_EFFECTS, "te_pa_actions_resume"))
        firms = body[body.index("every_company"):]
        self.assertEqual(set(re.findall(r"te_pa_month_shift = \{ VAR = (\w+) \}", firms)), self.ON_FIRM | self.PUTOFF)
        self.assertEqual(set(re.findall(r"te_pa_month_shift = \{ VAR = (\w+) \}", body[:body.index("every_company")])),
                         self.ON_COUNTRY)
        for word in ("set_variable", "te_pa_drop", "remove_variable", "te_pa_case_press"):
            self.assertNotIn(word, body)
        self.assertIn("te_pa_actions_resume = yes",
                      no_comments(block("common/scripted_effects/te_pa_core_effects.txt", "te_pa_resume")))

    def test_a_case_resumes_with_the_months_it_had(self):
        # off at month 15 with 5 months left, back at month 22: 5 months left, its level, floor and tally as they were
        e = Engine(te_history_month_index=22)
        f = firm(te_pa_init=1, te_pa_case_end=20, te_pa_case_press=2, te_pa_case_press_floor=2,
                 te_pa_case_press_sum=800, te_pa_case_press_n=4, te_pa_suit_immune_until=100)
        c = country(50, firms=[f])
        c.vars.update(te_pa_off_gap=7, te_pa_move_last=10)
        e.saved["te_pa_home"] = c
        e.run(e.EFFECTS["te_pa_actions_resume"], c)
        self.assertEqual(f.vars["te_pa_case_end"], 27.0)
        self.assertEqual(e.ev("te_pa_case_left_value", f), 5.0)
        self.assertEqual(f.vars["te_pa_suit_immune_until"], 107.0)
        self.assertEqual(c.vars["te_pa_move_last"], 17.0)
        for var, kept in (("te_pa_case_press", 2), ("te_pa_case_press_floor", 2), ("te_pa_case_press_sum", 800),
                          ("te_pa_case_press_n", 4)):
            self.assertEqual(f.vars[var], kept)
        # a firm without the marks gains none
        self.assertNotIn("te_pa_inquiry_until", f.vars)


class HoverTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.loc, _ = long_tooltip_audit.load_mod_loc(ROOT)
        cls.vanilla = long_tooltip_audit.load_vanilla_loc(ROOT)

    def value(self, key):
        return self.loc[key].value

    def lookup(self, key):
        if key in self.loc:
            return self.loc[key].value
        return self.vanilla.get(key)

    def closure(self, key):
        out, todo, seen = [], [key], set()
        while todo:
            k = todo.pop()
            if k in seen or k not in self.loc:
                continue
            seen.add(k)
            v = self.loc[k].value
            out.append(v)
            todo += re.findall(r"\$(\w+)\$", v) + re.findall(r"'(te_pa_\w+)'", v)
        return "\n".join(out)

    TERMS = ("chance", "strength", "ministry", "influence", "press", "more")

    def test_bring_suits_hover_prints_the_chance_and_its_terms(self):
        hover = self.closure("te_pa_sa_suit_btn_tt")
        for term in self.TERMS:
            self.assertIn(f"ScriptValue('te_pa_page_case_{term}')", hover)
        self.assertIn("ScriptValue('te_pa_case_base')", hover)
        self.assertIn("[concept_judicial_independence]", hover)
        self.assertIn("ExecuteTooltip", self.value("te_pa_sa_suit_btn_tt"))
        # the chance comes before the terms, the outcomes after
        does = self.value("te_pa_sa_suit_does_tt")
        self.assertIn("Won:", does)
        self.assertIn("Lost:", does)
        self.assertIn("secret", self.closure("te_pa_aw_case_terms"))

    def test_the_cards_line_while_the_case_runs(self):
        card = no_comments(gui_type("te_pa_card_cartel"))
        self.assertIn('tooltip = "te_pa_aw_case_odds_tt"', card)
        self.assertIn('text = "te_pa_aw_case_odds"', card)
        hover = self.closure("te_pa_aw_case_odds_tt")
        for term in self.TERMS:
            self.assertIn(f"te_pa_page_case_{term}", hover)
        self.assertIn("te_pa_page_case_chance", self.value("te_pa_aw_case_odds"))

    def test_the_grant_hover_for_a_suit(self):
        hover = self.closure("te_pa_answer_suit_grant_tt")
        for term in ("chance", "strength", "ministry", "influence", "more"):
            self.assertIn(f"GetPlayer.MakeScope.ScriptValue('te_pa_mv_case_{term}')", hover)
        self.assertIn("[concept_judicial_independence]", hover)
        self.assertIn("Won:", hover)
        # the end event points the hover at its target, and lets go after
        event = no_comments(block(EVENTS, "te_pa.2"))
        self.assertIn("set_variable = { name = te_pa_suit_view value = scope:te_pa_mv_target }", event)
        self.assertIn("after = {", event)
        self.assertIn("te_pa_drop = { VAR = te_pa_suit_view }", event[event.index("after = {"):])
        self.assertIn("te_pa_drop = { VAR = te_pa_suit_view }", block("common/scripted_effects/te_pa_core_effects.txt", "te_pa_teardown"))
        self.assertIn("var:te_pa_suit_view ?= {", block(ACTIONS_EFFECTS, "te_pa_actions_clear"))

    def test_the_figures_are_read_live(self):
        for name in ("te_pa_page_case_" + t for t in self.TERMS + ("sway", "pressable", "ministry_idle",
                                                                    "labor_ministry")):
            body = no_comments(block(WINDOW_VALUES, name))
            with self.subTest(value=name):
                self.assertIn("var:te_pa_r_firm ?=", body)
                self.assertNotIn("var:te_pa_r_", body.replace("var:te_pa_r_firm", ""))
        for name in ("te_pa_mv_case_" + t for t in ("chance", "strength", "ministry", "influence", "more")):
            body = no_comments(block(ACTIONS_VALUES, name))
            with self.subTest(value=name):
                self.assertIn("var:te_pa_suit_view", body)
                self.assertIn("var:te_pa_move_target ?=", body)

    def test_the_ministries_lines(self):
        """pa5: the Ministry of Consumer Protection's line shows only where it adds something (a cartel suit the law
        forbids, the ministry above 0), and where the law allows the cartel Bring Suit's hover says why it adds
        nothing; a labor case's hover gives the Ministry of Labor's part, up or down by its law. Each splices the
        institution's name."""
        terms = self.value("te_pa_aw_case_terms")
        self.assertIn("ScriptValue('te_pa_page_case_ministry'), '(CFixedPoint)0' ), 'te_pa_aw_case_ministry'", terms)
        self.assertIn("ScriptValue('te_pa_page_case_ministry_idle'), '(CFixedPoint)0' ), "
                      "'te_pa_aw_case_ministry_idle', 'te_pa_empty'", terms)
        self.assertLess(terms.index("te_pa_page_case_strength"), terms.index("te_pa_page_case_ministry"))
        self.assertLess(terms.index("te_pa_page_case_ministry"), terms.index("te_pa_page_case_influence"))
        # Our own ministry goes by its national name; a firm's own government's, by the neutral one.
        for key in ("te_pa_aw_case_ministry", "te_pa_aw_case_ministry_idle", "te_pa_mv_case_ministry_line"):
            with self.subTest(key=key):
                self.assertIn("[GetPlayer.GetCustom('te_institution_name_ministry_of_consumer_protection')]", self.value(key))
        self.assertIn("$institution_ministry_of_consumer_protection$", self.value("te_pa_det_case_ministry"))
        self.assertIn("allows this cartel", self.value("te_pa_aw_case_ministry_idle"))
        grant = self.value("te_pa_answer_suit_grant_tt")
        self.assertIn("ScriptValue('te_pa_mv_case_ministry'), '(CFixedPoint)0' ), 'te_pa_mv_case_ministry_line'", grant)
        self.assertIn("ScriptValue('te_pa_page_case_ministry'), '(CFixedPoint)0' ), 'te_pa_det_case_ministry'",
                      self.value("te_pa_det_case_tt"))
        labor = self.value("te_pa_det_case_labor_tt")
        self.assertIn("'te_pa_det_case_labor_up'", labor)
        self.assertIn("'te_pa_det_case_labor_down'", labor)
        for key in ("te_pa_det_case_labor_up", "te_pa_det_case_labor_down"):
            with self.subTest(key=key):
                self.assertIn("ScriptValue('te_pa_page_case_labor_ministry')|+0]", self.value(key))
                self.assertIn("$institution_ministry_of_labor$", self.value(key))
        # the buttons' "adds" is an upper bound now the ceiling can take some of it
        for key in ("te_pa_press_on_does_tt", "te_pa_press_heavy_does_tt"):
            self.assertIn("start adds up to", self.value(key))
        self.assertIn("ScriptValue('te_pa_case_max')", self.value("te_pa_press_at_ceiling_tt"))

    def test_each_hover_under_the_long_tooltip_audits_500(self):
        for key in ("te_pa_sa_suit_btn_tt", "te_pa_aw_case_odds_tt", "te_pa_answer_suit_grant_tt",
                    "te_pa_press_none_btn_tt", "te_pa_press_on_btn_tt", "te_pa_press_heavy_btn_tt",
                    "te_pa_det_case_tt", "te_pa_det_case_labor_tt"):
            with self.subTest(key=key):
                self.assertLess(long_tooltip_audit.rendered_length(self.value(key), self.lookup), 500)
        # Bring Suit with its own lines spliced in, the engine's cost lines aside
        whole = "\n".join(self.value(k) for k in ("te_pa_sa_suit_btn_tt", "te_pa_sa_suit_does_tt",
                                                   "te_pa_sa_cost_tt"))
        self.assertLess(long_tooltip_audit.rendered_length(whole, self.lookup), 650)

    def test_the_three_buttons_on_the_cartels_card(self):
        card = no_comments(gui_type("te_pa_card_cartel"))
        at = card.index("using = te_own_country_only")
        for level in ("none", "on", "heavy"):
            with self.subTest(level=level):
                self.assertIn(f"GetScriptedGui('te_pa_press_{level}_sgui')", card[at:])
                self.assertIn(f'tooltip = "te_pa_press_{level}_btn_tt"', card)
                self.assertIn(f"te_pa_press_{level}_btn", self.loc)
        self.assertIn("Not( GetMetaPlayer.IsObserver )", card[at:card.index("te_pa_press_none_sgui")])
        self.assertIn("ScriptValue('te_pa_page_case_pressable')", card)
        # each button, and the pressed stand-in that shows in its place at its level (te_pa_current_mark)
        self.assertEqual(card.count("te_pa_press_button = {"), 3)
        self.assertEqual(card.count("te_pa_current_mark = {"), 3)
        for n in range(3):
            in_force = ("EqualTo_CFixedPoint( ScriptContainer.MakeScope.ScriptValue('te_pa_page_case_press_level'), "
                        f"'(CFixedPoint){n}' )")
            self.assertEqual(card.count(f'visible = "[{in_force}]"'), 1)
            self.assertEqual(card.count(f'visible = "[Not( {in_force} )]"'), 1)
        button = no_comments(gui_type("te_pa_press_button"))
        self.assertIn("size = { 150 28 }", button)
        self.assertIn("max_width = 142", button)
        self.assertEqual(3 * 150 + 2 * 7, 464)
        for level in ("none", "on", "heavy"):
            label = self.loc[f"te_pa_press_{level}_btn"].value
            self.assertLessEqual(len(label) * 8.5 * 1.1, 142, label)
        sguis = text(SGUIS)
        for level, n in (("none", 0), ("on", 1), ("heavy", 2)):
            body = no_comments(block(SGUIS, f"te_pa_press_{level}_sgui"))
            with self.subTest(level=level):
                self.assertIn(f"te_pa_press_can_set_row = {{ LEVEL = {n} }}", body)
                self.assertIn("ai_is_valid = { always = no }", body)
                self.assertIn(f"te_pa_cmd_press = {{ LEVEL = {n} }}", body)
                self.assertIn("custom_tooltip = {", body)
                if n:
                    self.assertIn(f"te_pa_press_room_row = {{ LEVEL = {n} }}", body)
                else:
                    self.assertNotIn("te_pa_press_room_row", body)
        self.assertNotIn("te_pa_sa_press", sguis)
        # the level in force is not valid: its stand-in shows in the button's place
        row = no_comments(block(ACTIONS_TRIGGERS, "te_pa_press_can_set_row"))
        self.assertIn("te_pa_case_press_at_$LEVEL$ = yes", row)
        self.assertIn("te_pa_case_pressable = yes", row)


class OutcomeTest(unittest.TestCase):
    def closure(self, names):
        values, triggers = definitions("common/script_values"), definitions("common/scripted_triggers")
        seen, todo, out = set(), list(names), []
        while todo:
            n = todo.pop()
            if n in seen:
                continue
            seen.add(n)
            body = values.get(n, triggers.get(n))
            if body is None:
                continue
            flat = repr(body)
            out.append(flat)
            todo += re.findall(r"'(te_pa_\w+)'", flat)
        return "\n".join(out)

    def test_no_is_ai_in_the_outcome(self):
        self.assertNotIn("is_ai", self.closure(["te_pa_case_chance_value", "te_pa_case_chance_shown_value"]))
        # the verdict reads is_ai only to tell a player (its event)
        verdict = no_comments(block(ACTIONS_EFFECTS, "te_pa_case_verdict"))
        self.assertEqual(re.findall(r"limit = \{ is_ai = no \}\s*(\w+)", verdict), ["trigger_event"])
        self.assertEqual(verdict.count("is_ai"), 1)
        for rel, name in ((ACTIONS_EFFECTS, "te_pa_case_monthly"),
                          (ACTIONS_EFFECTS, "te_pa_press_refresh"), (ACTIONS_EFFECTS, "te_pa_case_press_end")):
            with self.subTest(effect=name):
                self.assertNotIn("is_ai", no_comments(block(rel, name)))

    def test_the_approval_cost_never_applies_under_1(self):
        ladder = no_comments(block(ACTIONS_EFFECTS, "te_pa_sa_backers_apply"))
        rungs = [float(x) for x in re.findall(r"multiplier = (\S+)", ladder)]
        self.assertEqual(rungs, [4.0, 3.0, 2.0, 1.0])
        self.assertTrue(all(r == int(r) and r >= 1 for r in rungs))
        limits = [float(x) for x in re.findall(r"te_pa_sa_backers_\$SIZE\$ >= (\S+)", ladder)]
        self.assertEqual(limits, [3.5, 2.5, 1.5, 0.5])
        # under half a point: no modifier, and a line of our own saying so
        cost = no_comments(block(ACTIONS_EFFECTS, "te_pa_sa_cost"))
        self.assertIn("te_pa_sa_backers_$SIZE$ < 0.5", cost)
        self.assertIn("custom_tooltip = te_pa_sa_no_approval_tt", cost)
        loc, _ = long_tooltip_audit.load_mod_loc(ROOT)
        self.assertIn("no approval", loc["te_pa_sa_no_approval_tt"].value.lower())
        # every te_pa_sa_backers modifier anywhere is at least 1
        for path in (ROOT / "common").rglob("te_pa_*.txt"):
            for m in re.finditer(r"name = te_pa_sa_backers\b[^{}]*multiplier = (\S+)", no_comments(
                    path.read_text(encoding="utf-8-sig"))):
                arg = m.group(1)
                value = float(arg) if re.fullmatch(r"[\d.]+", arg) else float(
                    definitions("common/script_values")[arg])
                with self.subTest(file=path.name, multiplier=arg):
                    self.assertGreaterEqual(value, 1)


if __name__ == "__main__":
    unittest.main()
