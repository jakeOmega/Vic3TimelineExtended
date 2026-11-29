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
- no is_ai in the outcome; the approval cost of a state action never applies a modifier under 1 (OutcomeTest).

Run: .venv/bin/python -m pytest test_private_actors_suit.py -q
"""

import itertools
import re
import unittest
from pathlib import Path

import long_tooltip_audit

ROOT = Path(__file__).resolve().parent
ACTIONS_VALUES = "common/script_values/te_pa_actions_values.txt"
WINDOW_VALUES = "common/script_values/te_pa_window_values.txt"
ACTIONS_EFFECTS = "common/scripted_effects/te_pa_actions_effects.txt"
ACTIONS_TRIGGERS = "common/scripted_triggers/te_pa_actions_triggers.txt"
SGUIS = "common/scripted_guis/te_pa_sguis.txt"
WIDGETS = "gui/te_pa_widgets.gui"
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
    body = text(WIDGETS)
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
            elif key == "add_modifier":
                self.modifiers[(id(s), args["name"])] = self.ev(args.get("multiplier", "1"), s)
            elif key.startswith("scope:"):
                self.run(arg, self.saved[key[6:]])
            elif arg == "yes" and key in self.EFFECTS:
                self.run(self.EFFECTS[key], s)
            elif isinstance(arg, list) and key in self.EFFECTS:
                self.run(self.substitute(self.EFFECTS[key], args), s)
            else:
                raise NotImplementedError(f"effect key {key}")


def country(ji=None, authority=0.0, firms=()):
    c = Scope("country", companies=firms)
    if ji is not None:
        c.vars["te_judicial_independence"] = ji
    c.values["te_pa_free_authority"] = authority
    for f in firms:
        f.owner = c
    return c


def firm(cartel=76.0, conn=26.0, reg=0.0, reg_known=1, month=0, **vars):
    f = Scope("company", **vars)
    f.vars.update(te_pa_cartel=cartel, te_pa_cartel_known=1, te_pa_conn=conn)
    if reg:
        f.vars.update(te_pa_reg=reg, te_pa_reg_known=reg_known)
    return f


def expected(cartel, conn, reg, ji, avg_authority, reg_seen=True):
    """The owner's terms (centered at the coordinator's 50, accepted by the owner), in Python."""
    sway = (100 - ji) / 100
    raw = (50 + 0.5 * (cartel - 50) - 0.3 * (conn + (reg if reg_seen else 0)) * sway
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


class PressureTest(unittest.TestCase):
    def month(self, e, f):
        """One month of a running case: te_pa_case_monthly's tally (the verdict's dispatch is not run here)."""
        e.run(e.EFFECTS["te_pa_case_press_tally"], f)

    def test_pressure_is_the_average_over_the_cases_months(self):
        for last_only, want in ((True, 200 / 12), (False, 200.0)):
            e = Engine(te_history_month_index=0)
            f = firm(76, 0, te_pa_case_end=12, te_pa_case_press_sum=0, te_pa_case_press_n=0)
            c = country(0, firms=[f])
            for m in range(1, 13):
                e.overrides["te_history_month_index"] = m
                if m == 12 or not last_only:
                    f.vars["te_pa_case_press"] = 2
                self.month(e, f)
            del f.vars["te_pa_case_end"]     # the verdict takes the mark first
            with self.subTest(last_only=last_only):
                self.assertAlmostEqual(e.ev("te_pa_case_press_avg_value", f), want)
                self.assertAlmostEqual(e.ev("te_pa_case_press_term", f), want / 100 * 20)
            self.assertIs(f.owner, c)

    def test_the_figure_banked_and_what_more_could_add(self):
        e = Engine(te_history_month_index=6)
        f = firm(76, 0, te_pa_case_end=12, te_pa_case_press_sum=600, te_pa_case_press_n=6)  # Pressure six months
        country(0, firms=[f])
        self.assertAlmostEqual(e.ev("te_pa_case_press_avg_value", f), 50.0)
        self.assertAlmostEqual(e.ev("te_pa_case_press_more_term", f), 200 * 6 / 12 / 100 * 20)
        # before the suit: nothing banked, up to Heavy Pressure's full points more
        fresh = firm(76, 0)
        country(0, firms=[fresh])
        self.assertEqual(e.ev("te_pa_case_press_term", fresh), 0.0)
        self.assertAlmostEqual(e.ev("te_pa_case_press_more_term", fresh), 40.0)

    def test_the_tally_runs_before_any_verdict(self):
        monthly = no_comments(block(ACTIONS_EFFECTS, "te_pa_case_monthly"))
        tally = monthly.index("te_pa_case_press_tally = yes")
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
        for call in ("te_pa_holds_known_cartel = yes", "te_pa_cartel_lawful = no", "te_pa_cartel_immune = no"):
            self.assertIn(call, pressable)
        # the verdict's own test of the same three, so the two cannot drift apart
        verdict = no_comments(block(ACTIONS_EFFECTS, "te_pa_case_verdict"))
        for call in ("te_pa_holds_known_cartel = yes", "te_pa_cartel_lawful = no", "te_pa_cartel_immune = no"):
            self.assertIn(call, verdict)

    def test_the_modifier_is_the_sum_over_running_suits_from_one_refresh_site(self):
        sites = []
        for folder in ("common", "events"):
            for path in (ROOT / folder).rglob("*.txt"):
                body = path.read_text(encoding="utf-8-sig")
                sites += [path.name for _ in re.finditer(r"add_modifier = \{\s*name = te_pa_suit_pressure\b", body)]
        self.assertEqual(sites, ["te_pa_actions_effects.txt"])
        refresh = no_comments(block(ACTIONS_EFFECTS, "te_pa_press_refresh"))
        self.assertIn("add_modifier = { name = te_pa_suit_pressure multiplier = var:te_pa_press_total }", refresh)
        self.assertLess(refresh.index("set_variable = { name = te_pa_press_total value = te_pa_press_total_value }"),
                        refresh.index("remove_modifier = te_pa_suit_pressure"))
        self.assertLess(refresh.index("remove_modifier = te_pa_suit_pressure"), refresh.index("add_modifier"))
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
        self.assertIn("remove_modifier = te_pa_suit_pressure", block(ACTIONS_EFFECTS, "te_pa_actions_teardown"))
        core = text("common/scripted_effects/te_pa_core_effects.txt")
        monthly = core[core.index("\nte_pa_monthly = {"):core.index("\n}", core.index("\nte_pa_monthly = {"))]
        self.assertLess(monthly.index("te_pa_quarter = yes"), monthly.index("te_pa_press_month = yes"))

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

    def ai_month(self, authority, levels):
        """An AI government's month over its running suits at these levels, with this much free authority."""
        e = Engine()
        firms = [firm(te_pa_case_end=10, **({"te_pa_case_press": lv} if lv else {})) for lv in levels]
        c = country(50, authority=authority, firms=firms)
        e.overrides.update(is_ai=1, te_pa_on=0)
        e.run(e.EFFECTS["te_pa_press_month"], c)
        return [int(f.vars.get("te_pa_case_press", 0)) for f in firms]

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

    def test_a_suit_brought_by_a_petition_is_the_same_suit(self):
        grant = block("common/scripted_effects/te_pa_trust_effects.txt", "te_pa_answer_suit_grant")
        self.assertIn("te_pa_case_begin = yes", grant)
        self.assertIn("te_pa_case_begin = yes", block(ACTIONS_EFFECTS, "te_pa_sa_suit"))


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

    TERMS = ("chance", "strength", "influence", "press", "more")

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
        for term in ("chance", "strength", "influence", "more"):
            self.assertIn(f"GetPlayer.MakeScope.ScriptValue('te_pa_mv_case_{term}')", hover)
        self.assertIn("[concept_judicial_independence]", hover)
        self.assertIn("Won:", hover)
        # the end event points the hover at its target, and lets go after
        event = no_comments(block(EVENTS, "te_pa.2"))
        self.assertIn("set_variable = { name = te_pa_suit_view value = scope:te_pa_mv_target }", event)
        self.assertIn("after = {", event)
        self.assertIn("te_pa_drop = { VAR = te_pa_suit_view }", event[event.index("after = {"):])
        self.assertIn("te_pa_drop = { VAR = te_pa_suit_view }", block(ACTIONS_EFFECTS, "te_pa_actions_teardown"))
        self.assertIn("var:te_pa_suit_view = scope:te_pa_cleared_firm", block(ACTIONS_EFFECTS, "te_pa_actions_clear"))

    def test_the_figures_are_read_live(self):
        for name in ("te_pa_page_case_" + t for t in self.TERMS + ("sway", "pressable")):
            body = no_comments(block(WINDOW_VALUES, name))
            with self.subTest(value=name):
                self.assertIn("var:te_pa_r_firm ?=", body)
                self.assertNotIn("var:te_pa_r_", body.replace("var:te_pa_r_firm", ""))
        for name in ("te_pa_mv_case_" + t for t in ("chance", "strength", "influence", "more")):
            body = no_comments(block(ACTIONS_VALUES, name))
            with self.subTest(value=name):
                self.assertIn("var:te_pa_suit_view", body)
                self.assertIn("var:te_pa_move_target ?=", body)

    def test_each_hover_under_the_long_tooltip_audits_500(self):
        for key in ("te_pa_sa_suit_btn_tt", "te_pa_aw_case_odds_tt", "te_pa_answer_suit_grant_tt",
                    "te_pa_press_none_btn_tt", "te_pa_press_on_btn_tt", "te_pa_press_heavy_btn_tt"):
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
        # the level in force is greyed: its own button is not valid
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
        for rel, name in ((ACTIONS_EFFECTS, "te_pa_case_press_tally"),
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
