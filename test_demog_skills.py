"""Demographics skills: six skills a state, the share of its workforce they train for each profession, and the hand-out.

Holds common/script_values/te_demog_skills_values.txt and common/scripted_effects/te_demog_skills_effects.txt to the
design in docs/superpowers/specs/2026-12-21-skill-areas-design.md and to vanilla:

- each profession's potential (te_demog_sk_pop_pots, which works the eleven out together) equals vanilla's own
  qualifications formula (vanilla_parsed pop_types) floored at 0, over pops of every type, literacy, wealth, acceptance
  and set of laws, with one recorded change (aristocrats' wealth gate 10, not 15);
- every coefficient and weight has exactly one call that reads it, and every call a constant;
- the caste, Edo and citizenship modifiers it reads exist, and each class's share is vanilla's roster's;
- step 2's eleven pop type overrides (common/pop_types/) are vanilla's files with only the qualifications formula
  wrapped: 0 under Full once the state has had its first hand-out, vanilla's formula otherwise;
- the hand-out sets qualifications only from the census's trained share, and the quarterly pulse calls it;
- the training and level modifier types exist and sit where the design puts them;
- a Python model of the target, the yearly step, the trained share and the spare on hand cases.

Run: python3 -m pytest test_demog_skills.py -q
"""
import json
import random
import re
import unittest
from decimal import ROUND_DOWN, Decimal
from pathlib import Path

from paradox_file_parser import ParadoxFileParser

ROOT = Path(__file__).resolve().parent
VALUES = ROOT / "common" / "script_values" / "te_demog_skills_values.txt"
EFFECTS = ROOT / "common" / "scripted_effects" / "te_demog_skills_effects.txt"
DEMOG_EFFECTS = ROOT / "common" / "scripted_effects" / "te_demog_effects.txt"
VANILLA = ROOT / "vanilla_parsed" / "common"

POP_TYPES = json.loads((VANILLA / "pop_types.json").read_text(encoding="utf-8"))
PROFESSIONS = sorted(k for k, v in POP_TYPES.items() if "qualifications" in v[1])


def _values():
    parser = ParadoxFileParser(script_values=True)
    parser.parse_file(str(VALUES), apply_directives=False)
    return parser.data


def _mod_names(folder, pattern):
    names = set()
    for path in (ROOT / "common" / folder).rglob("*.txt"):
        names.update(re.findall(pattern, path.read_text(encoding="utf-8-sig"), re.M))
    return names


class TestPotentials(unittest.TestCase):
    def test_every_profession_is_covered(self):
        self.assertEqual(len(PROFESSIONS), 11)
        values = _values()
        for p in PROFESSIONS:
            self.assertIn(f"te_demog_k_sk_l_{p}", values, p)
        text = EFFECTS.read_text(encoding="utf-8-sig")
        for call, times in (("te_demog_sk_init_prof", 2), ("te_demog_sk_pop_prof", 2), ("te_demog_sk_prof", 1),
                            ("te_demog_sk_country_prof", 1), ("te_demog_sk_sum_prof", 1), ("te_demog_sk_fin_prof", 1),
                            ("te_demog_sk_give_prof", 1)):
            self.assertEqual(sorted(re.findall(rf"{call} = \{{ P = (\w+) \}}", text)), sorted(PROFESSIONS * times), call)

    def test_potentials_are_vanillas_formulas(self):
        """Every pop's eleven te_sk_pot_<p> are what vanilla's formulas give it, to the engine's last decimal."""
        formulas = {}
        for p in PROFESSIONS:
            text = json.dumps(POP_TYPES[p][1]["qualifications"][1])
            if p == "clergymen":        # ROOT is the pop there and the state here, where the pop is PREV of its state
                self.assertEqual(text.count("ROOT.religion"), 1)
                text = text.replace("ROOT.religion", "PREV.religion")
            if p == "aristocrats":
                for old, new in (('">=", "15"', '">=", "10"'), ('"subtract": ["=", "14"]', '"subtract": ["=", "9"]')):
                    self.assertEqual(text.count(old), 1, old)
                    text = text.replace(old, new)
            formulas[p] = json.loads(text)
        text = EFFECTS.read_text(encoding="utf-8-sig")
        init, pots = _ordered(_body(text, "te_demog_sk_pots_init")), _ordered(_body(text, "te_demog_sk_pop_pots"))
        rng = random.Random(1)
        reached = set()
        for n in range(6000):
            pop = _some_pop(rng, sorted(POP_TYPES)[n % len(POP_TYPES)])
            local = {}
            _run(init, pop, local)
            _run(pots, pop, local)
            for p in PROFESSIONS:
                if p == pop["type"]:        # the hand-out gives a pop nothing for its own profession
                    self.assertLess(local[f"te_sk_pot_{p}"], 0, pop)
                    continue
                want = max(_formula(formulas[p], pop), Decimal(0))
                self.assertEqual(local[f"te_sk_pot_{p}"], want, (p, pop))
                reached.add((p, pop["type"], want > 0))
        for p in PROFESSIONS:       # the sample reaches both sides of every profession's gates
            self.assertTrue(any(q == p and above for q, _, above in reached), p)
            self.assertTrue(any(q == p and not above for q, _, above in reached), p)

    def test_the_handout_reads_the_potentials_it_worked_out(self):
        text = EFFECTS.read_text(encoding="utf-8-sig")
        handout = _body(text, "te_demog_sk_handout")
        self.assertEqual(handout.count("te_demog_sk_pots_init = yes"), 1)
        self.assertEqual(handout.count("te_demog_sk_pop_pots = yes"), 2)
        self.assertLess(handout.index("te_demog_sk_pots_init"), handout.index("every_scope_pop"))
        first, second = handout.split("every_scope_pop")[1:]
        for walk, call in ((first, "te_demog_sk_sum_prof"), (second, "te_demog_sk_give_prof")):
            self.assertLess(walk.index("te_demog_sk_pop_pots"), walk.index(call), call)
            self.assertIn("local_var:te_sk_pot_$P$", _body(text, call))
        self.assertGreater(_constants()["te_demog_k_sk_half"], 0)       # P / (P + K) never divides by 0
        # the types the walk skips when it counts the professions' own workers have no profession
        skipped = re.search(r"NOR = \{([^}]*)\}", first).group(1)
        self.assertEqual(sorted(re.findall(r"is_pop_type = (\w+)", skipped)),
                         sorted(set(POP_TYPES) - set(PROFESSIONS) - {"slaves"}))


# ---- A small reader of the potentials: vanilla's formulas (vanilla_parsed) and te_demog_sk_pop_pots ------------------
# Numbers are the engine's fixed point, five decimals, cut off after each step.

_VANILLA_VALUES = json.loads((VANILLA / "script_values.json").read_text(encoding="utf-8"))
STATUS = {k: Decimal(_VANILLA_VALUES[k][1]) for k in ("acceptance_status_4", "acceptance_status_5", "religious_acceptance_medium")}
COMPARE = {"=": lambda a, b: a == b, "<": lambda a, b: a < b, ">": lambda a, b: a > b, "<=": lambda a, b: a <= b, ">=": lambda a, b: a >= b}


def _cut(x):
    return Decimal(x).quantize(Decimal("0.00001"), ROUND_DOWN)


def _some_pop(rng, kind):
    pick = rng.choice
    return {
        "type": kind, "strata": pick(["lower", "middle", "upper"]),
        "literacy_rate": _cut(pick(["0", "0.05", "0.1", "0.15", "0.2", "0.20001", "0.33333", "0.61803", "0.98765", "1"])),
        "wealth": Decimal(pick([0, 1, 4, 5, 6, 9, 10, 11, 14, 15, 19, 20, 21, 30, 31, 47, 80])),
        "serf": kind == "peasants" and rng.random() < 0.5,
        "culture_acceptance": pick([Decimal(20), Decimal(60), Decimal(61), Decimal(90)]),
        "pop_acceptance": pick([Decimal(20), Decimal(60), Decimal(79), Decimal(80), Decimal(95)]),
        "religion_acceptance": pick([Decimal(5), Decimal(15), Decimal(100)]), "atheist": rng.random() < 0.2,
        "laws": {x for x in ("law_total_separation", "law_peasant_levies", "law_warrior_caste") if rng.random() < 0.3},
        "war": rng.random() < 0.5, "employed": rng.random() < 0.7, "deployed": rng.random() < 0.6,
    }


def _ordered(text):
    """Paradox script as [(key, operator, text or list)], in order and with repeated keys (the parser merges them)."""
    tokens = re.findall(r'"[^"]*"|[{}]|[<>]=?|=|[^\s{}<>=]+', re.sub(r"#.*", "", text[text.index("{") + 1:]))

    def block(i):
        out = []
        while i < len(tokens) and tokens[i] != "}":
            key, op, value = tokens[i:i + 3]
            i += 3
            if value == "{":
                value, i = block(i)
            out.append((key, op, value))
        return out, i + 1
    return block(0)[0]


def _entries(block):
    """vanilla_parsed's dict as _ordered's list. It keeps a repeated key's values in one list, so the order between keys is
    lost: the formulas' sums come before their `if`s, and an `else_if` or `else` belongs to the last `if`."""
    rows = []
    for key, value in block.items():
        for op, v in (value if isinstance(value[0], list) else [value]):
            rows.append((key, op, _entries(v) if isinstance(v, dict) else v))
    return sorted(rows, key=lambda r: ("if", "else_if", "else").index(r[0]) + 1 if r[0] in ("if", "else_if", "else") else 0)


def _formula(block, pop):
    return _value(_entries(block), pop, {})


def _number(token, pop, local):
    if token.startswith("local_var:"):
        return local[token[10:]]
    if token in STATUS:
        return STATUS[token]
    return pop[token] if token in ("literacy_rate", "wealth", "pop_acceptance") else _cut(token)


def _value(v, pop, local):
    if isinstance(v, str):
        return _number(v, pop, local)
    total, done = Decimal(0), False
    for key, _, x in v:
        if key in ("if", "else_if", "else"):
            done = done and key != "if"
            if not done and (key == "else" or _holds(dict((k, c) for k, _, c in x)["limit"], pop, local)):
                done = True
                total = _apply(total, [r for r in x if r[0] != "limit"], pop, local)
        else:
            total = _apply(total, [(key, "=", x)], pop, local)
    return total


def _apply(total, rows, pop, local):
    if any(k in ("if", "else_if", "else") for k, _, _ in rows):
        # a branch with branches of its own: its sums first, then the inner ones on the running total
        done = False
        for key, op, x in rows:
            if key not in ("if", "else_if", "else"):
                total = _apply(total, [(key, op, x)], pop, local)
                continue
            done = done and key != "if"
            if not done and (key == "else" or _holds(dict((k, c) for k, _, c in x)["limit"], pop, local)):
                done = True
                total = _apply(total, [r for r in x if r[0] != "limit"], pop, local)
        return total
    for key, _, x in rows:
        if key == "desc":
            continue
        n = _value(x, pop, local)
        total = _cut({"value": lambda: n, "add": lambda: total + n, "subtract": lambda: total - n, "multiply": lambda: total * n,
                      "divide": lambda: total / n, "min": lambda: max(total, n), "max": lambda: min(total, n)}[key]())
    return total


def _holds(rows, pop, local):
    return all(_test(*row, pop, local) for row in rows)


def _test(key, op, x, pop, local):
    if key in ("OR", "NOT"):
        found = any(_test(*row, pop, local) for row in x)
        return found if key == "OR" else not found
    if key in ("AND", "state", "owner", "workplace"):
        return _holds(x, pop, local)
    if key in ("state_cultural_acceptance", "state_religious_acceptance"):
        (_, _, target), (_, compare, bar) = x
        which = {"PREV.culture": "culture_acceptance", "PREV.religion": "religion_acceptance"}[target]
        return COMPARE[compare](pop[which], STATUS[bar])
    if key in ("has_law", "has_law_or_variant"):
        return x.removeprefix("law_type:") in pop["laws"]
    if key == "religion":
        return {"rel:atheist": pop["atheist"]}[x]
    if key in ("is_pop_type", "strata"):
        return x == pop["type" if key == "is_pop_type" else "strata"]
    flags = {"is_peasant_under_serfdom": "serf", "is_at_war": "war", "is_employed": "employed", "has_deployed_units": "deployed"}
    if key in flags:
        return pop[flags[key]] == (x == "yes")
    return COMPARE[op](_number(key, pop, local), _number(x, pop, local))


def _run(rows, pop, local):
    done = False
    for key, _, x in rows:
        if key in ("if", "else_if", "else"):
            done = done and key != "if"
            if not done and (key == "else" or _holds(dict((k, c) for k, _, c in x)["limit"], pop, local)):
                done = True
                _run([r for r in x if r[0] != "limit"], pop, local)
        elif key == "owner":
            _run(x, pop, local)
        else:
            args = {k: v for k, _, v in x}
            name = args.pop("name")
            if key == "set_local_variable":
                local[name] = _value(args.pop("value"), pop, local)
            elif key == "change_local_variable":
                local[name] = _apply(local[name], [(k, "=", v) for k, v in args.items()], pop, local)
            else:
                raise AssertionError(f"{key}: teach this reader the new effect")


class TestNames(unittest.TestCase):
    def test_modifiers_exist(self):
        """A modifier name with a typo reads 0 and logs nothing."""
        types = set(json.loads((VANILLA / "modifier_types.json").read_text(encoding="utf-8")))
        named = set(re.findall(r"modifier:(\w+)", VALUES.read_text(encoding="utf-8-sig")))
        self.assertGreater(len(named), 30)
        types |= _mod_names("modifier_type_definitions", r"^(country_(?:(?:em|m)igrant_skill|refugee_intake)_mult|state_people_taught_add) = \{")
        self.assertEqual(sorted(named - types), [])

    def test_no_calendar(self):
        """The owner's rule (2026-12-21): set the initial conditions and let the system run, no date blends."""
        self.assertNotIn("te_demog_year", VALUES.read_text(encoding="utf-8-sig"))
        text = EFFECTS.read_text(encoding="utf-8-sig")
        uses = [ln.strip() for ln in text.splitlines() if "te_demog_year" in ln and "debug_log" not in ln]
        self.assertEqual(uses, ["var:te_dg_sk_year < te_demog_year",
                                "set_variable = { name = te_dg_sk_year value = te_demog_year }",
                                "var:te_dg_sk_pool_year < te_demog_year",
                                "set_variable = { name = te_dg_sk_pool_year value = te_demog_year }",
                                "set_variable = { name = te_dg_sk_pool_year value = te_demog_year }"])


class TestPopTypeOverrides(unittest.TestCase):
    def _mod(self, p):
        parser = ParadoxFileParser()
        parser.parse_file(str(ROOT / "common" / "pop_types" / f"{p}.txt"), apply_directives=False)
        return parser.data[p][1]

    def test_every_other_field_is_vanillas(self):
        for p in PROFESSIONS:
            mod = {k: v for k, v in self._mod(p).items() if k != "qualifications"}
            vanilla = {k: v for k, v in POP_TYPES[p][1].items() if k != "qualifications"}
            self.assertEqual(json.dumps(mod, sort_keys=True), json.dumps(vanilla, sort_keys=True), p)

    def test_the_formula_is_zero_where_the_census_hands_out_and_vanillas_elsewhere(self):
        for p in PROFESSIONS:
            q = self._mod(p)["qualifications"][1]
            self.assertEqual(sorted(q), ["else", "if"], p)
            limit = json.dumps(q["if"][1]["limit"])
            self.assertIn("te_demog_effects_run", limit, p)
            self.assertIn("te_dg_sk_live", limit, p)
            self.assertEqual(list(q["if"][1]["value"][1]["value"]), ["=", "0"], p)
            self.assertEqual(json.dumps(q["else"][1]), json.dumps(POP_TYPES[p][1]["qualifications"][1]), p)


class TestHandout(unittest.TestCase):
    def test_only_the_handout_sets_qualifications(self):
        text = EFFECTS.read_text(encoding="utf-8-sig")
        self.assertEqual(text.count("set_pop_qualifications = {"), 1)
        give = text[text.index("\nte_demog_sk_give_prof = {"):]
        self.assertIn("set_pop_qualifications", give[:give.index("\n}\n")])
        self.assertNotIn("set_pop_qualifications = {", VALUES.read_text(encoding="utf-8-sig"))

    def test_the_handout_marks_the_state_and_is_gated_on_full(self):
        text = EFFECTS.read_text(encoding="utf-8-sig")
        body = text[text.index("te_demog_sk_handout = {"):]
        body = body[:body.index("\n}\n")]
        self.assertIn("te_demog_effects_run = yes", body)
        self.assertIn("name = te_dg_sk_live", body)
        self.assertEqual(sorted(re.findall(r"te_demog_sk_give_prof = \{ P = (\w+) \}", body)), PROFESSIONS)

    def test_the_quarterly_pulse_calls_it(self):
        text = (ROOT / "common" / "on_actions" / "te_demog_on_actions.txt").read_text(encoding="utf-8-sig")
        self.assertIn("te_demog_sk_quarterly_on_action", text)
        self.assertIn("te_demog_sk_quarterly = yes", text)


class TestWiring(unittest.TestCase):

    def test_hooked_into_the_census_walk(self):
        text = DEMOG_EFFECTS.read_text(encoding="utf-8-sig")
        for call in ("te_demog_sk_walk_init", "te_demog_sk_walk_pop", "te_demog_sk_walk_store", "te_demog_sk_country"):
            self.assertEqual(text.count(f"{call} = yes"), 1, call)

    def test_the_log_line_names_every_profession_and_skill(self):
        line = re.search(r'debug_log = "(TE_INFO demog_skills[^"]*)"', EFFECTS.read_text(encoding="utf-8-sig")).group(1)
        for p in PROFESSIONS:
            self.assertIn(f"'te_dg_sk_{p}'", line)
            self.assertIn(f"'te_dg_skr_{p}'", line)
        for a in SKILLS:
            self.assertIn(f"'te_dg_sk_{a}'", line)
            self.assertIn(f"'te_dg_skt_{a}'", line)

    def test_the_spare_is_counted_afresh_each_quarter(self):
        """Handing out the yearly spare four times would let hiring run past the trained (the design's cap)."""
        text = EFFECTS.read_text(encoding="utf-8-sig")
        body = _body(text, "te_demog_sk_fin_prof")
        self.assertNotIn("te_dg_sko_", body)
        for part in ("var:te_dg_sk_$P$", "local_var:te_sk_w", "local_var:te_sk_wf_$P$", "te_demog_k_sk_floor"):
            self.assertIn(part, body)
        handout = _body(text, "te_demog_sk_handout")
        self.assertLess(handout.index("name = te_sk_w value = 0"), handout.index("te_sk_w add = workforce"))


SKILLS = ["letters", "science", "mechanics", "crafts", "commerce", "command"]
FEATURES = ["lit_all", "lit_acc", "lit_favored", "lit_plain", "wealth_acc", "wealth_over10", "wealth_over5"]


def _body(text, name):
    body = text[text.index(f"\n{name} = {{"):]
    return body[:body.index("\n}\n")]


def _constants():
    return {k: float(v[1]) for k, v in _values().items() if k.startswith("te_demog_k_sk_") and isinstance(v[1], str)}


def _coefficients(k):
    return {a: {f: k[f"te_demog_k_sk_c_{a}_{f}"] for f in FEATURES if f"te_demog_k_sk_c_{a}_{f}" in k} for a in SKILLS}


def _weights(k):
    return {p: {a: k[f"te_demog_k_sk_w_{p}_{a}"] for a in SKILLS if f"te_demog_k_sk_w_{p}_{a}" in k} for p in PROFESSIONS}


class TestSkills(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.k = _constants()
        cls.text = EFFECTS.read_text(encoding="utf-8-sig")

    def test_weights_add_up_to_one(self):
        for p, w in _weights(self.k).items():
            self.assertAlmostEqual(sum(w.values()), 1, msg=p)
            self.assertTrue(all(v > 0 for v in w.values()), p)
            self.assertGreater(self.k[f"te_demog_k_sk_l_{p}"], 0, p)

    def test_the_calls_match_the_constants(self):
        pairs = sorted((p, a) for p, w in _weights(self.k).items() for a in w)
        self.assertEqual(sorted(re.findall(r"te_demog_sk_add_weight = \{ P = (\w+) A = (\w+) \}", self.text)), pairs)
        feats = sorted((a, f) for a, c in _coefficients(self.k).items() for f in c)
        self.assertEqual(sorted(re.findall(r"te_demog_sk_add_feature = \{ A = (\w+) F = (\w+) \}", self.text)), feats)
        names = {n for n in self.k if re.match(r"te_demog_k_sk_[cw]_", n)}
        self.assertEqual(len(names), len(pairs) + len(feats))
        for call in ("te_demog_sk_store_area", "te_demog_sk_country_area"):
            self.assertEqual(sorted(re.findall(rf"{call} = \{{ A = (\w+) \}}", self.text)), sorted(SKILLS), call)

    def test_the_pool_reads_every_weight(self):
        """A profession missing from a skill's call would draw no training to its jobs."""
        for a in SKILLS:
            want = sorted(p for p, w in _weights(self.k).items() if a in w)
            calls = re.findall(r"te_demog_sk_pool_add = \{ P = (\w+) A = (\w+) \}", _body(self.text, f"te_demog_sk_pool_call_{a}"))
            self.assertEqual(sorted(calls), [(p, a) for p in want], a)
        self.assertEqual(sorted(re.findall(r"te_demog_sk_pool_area = \{ A = (\w+) \}", self.text)), sorted(SKILLS))
        country = _body(self.text, "te_demog_sk_country")
        self.assertLess(country.index("te_demog_sk_pool = yes"), country.index("te_demog_sk_country_prof"))

    def test_the_tooltips_show_the_pools_move(self):
        loc = (ROOT / "localization" / "english" / "te_miscellaneous_l_english.yml").read_text(encoding="utf-8-sig")
        for a in SKILLS:
            line = re.search(rf"(?m)^ te_demog_st_sk_atl_{a}:0 .*$", loc).group(0)
            self.assertIn(f"Var('te_dg_skp_{a}')", line)
        self.assertEqual(self.k["te_demog_k_sk_pool"], 0.01)   # the Help page and the guide say 1%
        self.assertIn("every state puts 1% of its skills into a national pool", loc)

    def test_people_who_came_with_land_start_at_the_target(self):
        store = re.sub(r"\s+", " ", _body(self.text, "te_demog_sk_walk_store"))
        self.assertIn("name = te_sk_land value = { value = var:te_dg_land_net divide = { value = var:te_dg_people min = 1 } max = 1 }", store)
        area = re.sub(r"\s+", " ", _body(self.text, "te_demog_sk_store_area"))
        self.assertIn("add = { value = local_var:te_sk_t_$A$ subtract = local_var:te_sk_h multiply = local_var:te_sk_land }", area)

    def test_the_world_pool_covers_every_skill(self):
        world = _body(self.text, "te_demog_sk_world")
        for call in ("te_demog_sk_world_add", "te_demog_sk_world_store"):
            self.assertEqual(sorted(re.findall(rf"{call} = \{{ A = (\w+) \}}", world)), sorted(SKILLS), call)
        for a in SKILLS:
            for part in ("wm", "wk"):
                self.assertIn(f"name = te_sk_{part}_{a} value = 0", world)
        on_actions = (ROOT / "common" / "on_actions" / "te_demog_on_actions.txt").read_text(encoding="utf-8-sig")
        self.assertEqual(on_actions.count("te_demog_sk_world = yes"), 1)

    def test_a_country_never_gains_by_losing_people(self):
        extra = _body(VALUES.read_text(encoding="utf-8-sig"), "te_demog_sk_leaver_extra")
        self.assertIn("min = 0", extra)
        self.assertEqual(self.k["te_demog_k_sk_leaver"], 0.2)   # the Help page and the guide say 20%

    def test_every_feature_is_zeroed_and_summed(self):
        init, pop = _body(self.text, "te_demog_sk_walk_init"), _body(self.text, "te_demog_sk_walk_pop")
        for f in FEATURES:
            self.assertIn(f"name = te_sk_f_{f} value = 0", init)
            self.assertIn(f"name = te_sk_f_{f} add", pop)

    def test_every_skill_is_one_for_the_reference_worker(self):
        """An accepted, fully literate worker of wealth 20 in an ordinary job (not a favored one): the coefficients' scale."""
        ref = features(literacy=1, wealth=20)
        for a, c in _coefficients(self.k).items():
            self.assertAlmostEqual(sum(v * ref[f] for f, v in c.items()), 1, delta=0.03, msg=a)

    def test_engineers_lean_on_science_and_never_get_harder(self):
        self.assertEqual(_weights(self.k)["engineers"], {"science": 0.7, "mechanics": 0.3})


class TestPublicBonus(unittest.TestCase):
    """A broadly skilled public's six bonuses, and the one scale they read (owner, 2026-12-23)."""

    FULL = {"letters": {"country_bureaucracy_mult": 0.1}, "science": {"state_chronic_mortality_mult": -0.1},
            "mechanics": {"building_group_bg_manufacturing_throughput_add": 0.075},
            "crafts": {"goods_output_services_mult": 0.1},
            "commerce": {f"state_{p}_investment_pool_contribution_add": 0.03 for p in PROFESSIONS + ["laborers", "soldiers"]},
            "command": {"building_training_rate_mult": 0.3, "unit_morale_recovery_mult": 0.1}}

    @classmethod
    def setUpClass(cls):
        cls.k = _constants()
        cls.text = EFFECTS.read_text(encoding="utf-8-sig")

    def share(self, states):
        """te_dg_skb_<a> over (skill, workforce) states, as te_demog_sk_public_area."""
        start, span = self.k["te_demog_k_sk_public_start"], self.k["te_demog_k_sk_public_span"]
        return sum(min(max((s - start) / span, 0), 1) * n for s, n in states) / sum(n for _, n in states)

    def test_the_modifiers_carry_the_approved_figures(self):
        parser = ParadoxFileParser()
        parser.parse_file(str(ROOT / "common/static_modifiers/te_demog_skills_modifiers.txt"), apply_directives=False)
        got = {n: {k: float(v[1]) for k, v in body[1].items() if k != "icon"} for n, body in parser.data.items()}
        self.assertEqual(got, {f"te_demog_sk_public_{a}": v for a, v in self.FULL.items()})

    def test_the_tooltips_give_the_same_figures(self):
        loc = (ROOT / "localization/english/te_miscellaneous_l_english.yml").read_text(encoding="utf-8-sig")
        for a, fields in self.FULL.items():
            line = re.search(rf"(?m)^ te_demog_sk_atl_{a}:0 .*$", loc).group(0)
            self.assertIn(f"Var('te_dg_skb_{a}')", line)
            for v in set(fields.values()):
                self.assertIn(f"#G {v * 100:+g}%#!", line)

    def test_the_stars_hover_gives_the_effect_in_force(self):
        """The share held times the modifier's own figure, a line for each effect."""
        loc = (ROOT / "localization/english/te_miscellaneous_l_english.yml").read_text(encoding="utf-8-sig")
        for a, fields in self.FULL.items():
            line = re.search(rf"(?m)^ te_demog_sk_star_{a}:0 .*$", loc).group(0)
            shown = re.findall(rf"Multiply_CFixedPoint\( Country\.MakeScope\.Var\('te_dg_skb_{a}'\)\.GetValue, "
                               r"'\(CFixedPoint\)([-\d.]+)' \)", line)
            self.assertEqual({float(v) for v in shown}, set(fields.values()), a)
            for v in set(fields.values()):
                self.assertIn(f"{v * 100:+g}%", line.split("of the full")[1])

    def test_starts_at_one_and_is_full_at_four(self):
        self.assertEqual([self.share([(s, 1)]) for s in (0.5, 1, 2.5, 4, 9)], [0, 0, 0.5, 1, 1])
        self.assertAlmostEqual(self.share([(9, 100), (0.2, 300)]), 0.25)     # a brilliant capital, a neglected country

    def test_one_refresh_site_under_full_only(self):
        self.assertEqual(self.text.count("add_modifier = {"), 1)
        area = _body(self.text, "te_demog_sk_public_area")
        self.assertLess(area.index("te_demog_effects_run = yes"), area.index("every_scope_state"))
        self.assertLess(area.index("remove_modifier"), area.index("add_modifier"))
        for call, body in (("te_demog_sk_public_area", _body(self.text, "te_demog_sk_country")),
                           ("te_demog_sk_public_off", _body(self.text, "te_demog_sk_public_clear"))):
            self.assertEqual(re.findall(rf"{call} = \{{ A = (\w+) \}}", body), SKILLS, call)
        on_actions = (ROOT / "common/on_actions/te_demog_on_actions.txt").read_text(encoding="utf-8-sig")
        self.assertEqual(on_actions.count("te_demog_sk_public_clear = yes"), 1)

    def test_an_older_save_is_converted_once_before_any_read(self):
        """Every skill whose unit isn't 1 is converted, in states, countries and the world's figures."""
        body = _body(self.text, "te_demog_sk_rescale")
        self.assertLess(body.index("name = te_dg_sk_unit"), body.index("every_state"))
        moved = [a for a in SKILLS if self.k[f"te_demog_k_sk_u_{a}"] != 1]
        self.assertEqual(re.findall(r"te_demog_sk_rescale_area = \{ A = (\w+) \}", body), moved * 2)
        self.assertEqual(re.findall(r"set_global_variable = \{ name = te_dg_wsk_(\w+)", body), moved)
        for name, first in (("te_demog_sk_walk_store", "name = te_dg_sk_year value"), ("te_demog_sk_world", "every_country"),
                            ("te_demog_sk_country", "te_demog_sk_pool = yes")):
            host = _body(self.text, name)
            self.assertLess(host.index("te_demog_sk_rescale = yes"), host.index(first), name)

    def test_the_unit_changes_nobodys_training(self):
        """The units cancel between a skill's target and the professions that read it."""
        plain = dict(self.k, **{f"te_demog_k_sk_u_{a}": 1.0 for a in SKILLS})
        pops = [(1000.0, 1.0, features(0.7, 14)), (400.0, 0.8, features(0.3, 8, accepted=False))]
        for p in PROFESSIONS:
            self.assertAlmostEqual(trained(targets(pops), p), trained(targets(pops, k=plain), p, k=plain), msg=p)
        self.assertIn("divide = { value = te_demog_k_sk_u_$A$ min = 0.1 }", _body(self.text, "te_demog_sk_store_area"))
        self.assertEqual(_body(self.text, "te_demog_sk_add_weight").count("multiply = te_demog_k_sk_u_$A$"), 2)


class TestClassShares(unittest.TestCase):
    """te_demog_sk_law_mult's class shares are vanilla's rosters over the eight professions that can run short
    (common/social_classes, vanilla 1.15; not in vanilla_parsed, so copied here)."""

    BINDING = {"academics", "bureaucrats", "clergymen", "clerks", "engineers", "machinists", "officers", "shopkeepers"}
    ROSTERS = {
        "strata_samurai_high": {"aristocrats", "academics", "officers"},
        "strata_samurai_low": {"bureaucrats", "soldiers"},
        "strata_religious": {"clergymen"},
        "strata_commoners_peasants": {"farmers", "laborers", "peasants"},
        "strata_commoners_townspeople": {"capitalists", "shopkeepers", "clerks", "machinists", "engineers"},
        "strata_outcastes": {"slaves"},
        "brahmins": {"academics", "bureaucrats", "clergymen"},
        "kshatriyas": {"aristocrats", "capitalists", "engineers", "officers"},
        "vaishyas": {"clerks", "farmers", "shopkeepers"},
        "shudras": {"laborers", "machinists", "peasants", "soldiers"},
        "dalit": {"slaves"},
    }

    def test_shares(self):
        text = VALUES.read_text(encoding="utf-8-sig")
        body = _body(text, "te_demog_sk_law_mult")
        named = re.findall(r"has_social_class = (\w+)", body)
        self.assertEqual(sorted(named), sorted([*self.ROSTERS, "te_officers_caste", "te_soldiers_caste"]))
        # The mod's split classes read their old caste's lines, so the rosters keep their professions.
        self.assertIn("OR = { has_social_class = kshatriyas has_social_class = te_officers_caste }", body)
        self.assertIn("OR = { has_social_class = shudras has_social_class = te_soldiers_caste }", body)
        for c, roster in self.ROSTERS.items():
            share = len(roster & self.BINDING) / 8
            for kind, want in (("same", share), ("other", 1 - share)):
                m = re.search(rf"country_{c}_qualification_growth_{kind}_class_mult(?: multiply = ([\d.]+))?", body)
                self.assertEqual(0 if m is None else float(m.group(1) or 1), want, (c, kind))


class TestModifierTypes(unittest.TestCase):
    TYPES = ROOT / "common" / "modifier_type_definitions" / "demographics_skills_modifier_types.txt"

    def test_every_type_is_read(self):
        named = set(re.findall(r"(?m)^(\w+) = \{", self.TYPES.read_text(encoding="utf-8-sig")))
        read = {f"state_skill_{a}_training_mult" for a in SKILLS} | {f"state_skill_need_{p}_add" for p in PROFESSIONS} \
            | {f"state_skill_level_{p}_mult" for p in PROFESSIONS} \
            | {"country_migrant_skill_mult", "country_emigrant_skill_mult", "country_immigrant_family_add",
               "country_refugee_intake_mult", "state_adult_training_add", "state_people_taught_add"}
        self.assertEqual(named, read)
        text = EFFECTS.read_text(encoding="utf-8-sig")
        self.assertIn("modifier:state_skill_$A$_training_mult", text)
        self.assertIn("modifier:state_skill_need_$P$_add", text)
        self.assertIn("modifier:state_skill_level_$P$_mult", text)
        self.assertIn("te_demog_k_sk_adult add = modifier:state_adult_training_add", text)
        values = VALUES.read_text(encoding="utf-8-sig")
        self.assertIn("modifier:country_migrant_skill_mult", _body(values, "te_demog_sk_arrival_draw"))
        self.assertIn("modifier:country_emigrant_skill_mult", _body(values, "te_demog_sk_leaver_extra"))
        demog = (ROOT / "common" / "script_values" / "te_demog_values.txt").read_text(encoding="utf-8-sig")
        self.assertIn("owner.modifier:country_immigrant_family_add", _body(demog, "te_demog_family_law"))

    def test_a_building_that_trains_by_the_level_says_how_many_it_teaches(self):
        """state_people_taught_add stands beside every per-level state_pop_qualifications_mult, at te_demog_k_sk_taught a
        whole point: without it a large state's levels would count whole. A wonder is one building and keeps its percentage."""
        unit = _constants()["te_demog_k_sk_taught"]
        vanilla = json.loads((ROOT / "vanilla_parsed" / "common" / "pms.json").read_text(encoding="utf-8"))
        trains, taught = {}, {}
        for name, (_, body) in vanilla.items():
            for scale in body.get("state_modifiers", [0, {}])[1].values():
                if "state_pop_qualifications_mult" in scale[1]:
                    trains[name] = float(scale[1]["state_pop_qualifications_mult"][1])
        for path in sorted((ROOT / "common" / "production_methods").glob("*.txt")):
            name = None
            for line in path.read_text(encoding="utf-8-sig").splitlines():
                top = re.match(r"(?:\w+:)?(\w+) = \{", line)
                name = top.group(1) if top else name
                for key, found in (("state_pop_qualifications_mult", trains), ("state_people_taught_add", taught)):
                    m = re.match(rf"\s+{key} = ([\d.]+)", line)
                    if m:
                        found[name] = float(m.group(1))
        self.assertIn("pm_scholastic_education", trains)
        trains.pop("pm_wonder_international_space_station")
        self.assertEqual(taught, {name: q * unit for name, q in trains.items()})

    def test_the_tooltips_give_the_rise_as_a_percentage(self):
        """A method's figure counts jobs; its tooltip says what it comes to, as a share of the 1836 level."""
        values = VALUES.read_text(encoding="utf-8-sig")
        loc = "".join((ROOT / "localization/english" / f).read_text(encoding="utf-8-sig")
                      for f in ("te_modifiers_l_english.yml", "te_miscellaneous_l_english.yml"))
        for p in PROFESSIONS:
            with self.subTest(profession=p):
                for name in (f"te_demog_sk_rise_{p}", f"te_demog_sk_rise_st_{p}"):
                    self.assertIn(f"divide = {{ value = te_demog_k_sk_l_{p} min = 0.1 }}", _body(values, name))
                for key in (f"state_skill_need_{p}_add_desc", f"state_skill_level_{p}_mult_desc"):
                    self.assertRegex(loc, rf"(?m)^ {key}:0 .*'te_demog_sk_rise_{p}_ingame'.*\[concept_trained_workforce\]")
                self.assertRegex(loc, rf"(?m)^ te_demog_sk_rise_{p}_now:0 .*ScriptValue\('te_demog_sk_rise_{p}'\)\|%0\]")
                self.assertRegex(loc, rf"(?m)^ te_demog_sk_tt_{p}:0 .*ScriptValue\('te_demog_sk_rise_{p}'\)")
                self.assertRegex(loc, rf"(?m)^ te_demog_st_sk_tt_{p}:0 .*ScriptValue\('te_demog_sk_rise_st_{p}'\)")

    def test_the_laws_carry_the_approved_migrant_figures(self):
        """The owner's list of 2026-12-21 ("we can tweak numbers in playtesting"): who carries each migrant type."""
        carried = {}
        for folder in ("laws", "institutions"):
            for path in sorted((ROOT / "common" / folder).glob("*.txt")):
                name = None
                for line in path.read_text(encoding="utf-8-sig").splitlines():
                    top = re.match(r"(?:\w+:)?(\w+) = \{", line)
                    name = top.group(1) if top else name
                    m = re.match(r"\s+(country_(?:migrant_skill|emigrant_skill)_mult|country_immigrant_family_add) = (\S+)", line)
                    if m:
                        carried.setdefault(m.group(1), {})[name] = float(m.group(2))
        self.assertEqual(carried, {
            "country_migrant_skill_mult": {
                "law_guest_workers": -0.15, "law_selective_immigration": 0.5, "law_ministry_of_science": 0.1,
                "law_border_inspection": 0.05, "law_migration_controls": 0.1, "law_national_quotas": 0.1},
            "country_immigrant_family_add": {"law_guest_workers": -0.4, "law_selective_immigration": -0.15},
            "country_emigrant_skill_mult": {
                "law_closed_borders": -0.5, "law_outlawed_dissent": 0.2, "law_censorship": 0.1,
                "law_protected_speech": -0.1, "law_serfdom": 0.1, "law_ministry_of_science": -0.1,
                "law_minority_rights_violent_hostility": 0.4, "law_minority_rights_ghettoization": 0.25,
                "law_minority_rights_discrimination": 0.1}})

    def test_schools_and_ministries_carry_the_training(self):
        text = (ROOT / "common" / "institutions" / "extra_institutions.txt").read_text(encoding="utf-8-sig")
        for inst, skill, value in (("INJECT:institution_schools", "science", "0.33"),
                                   ("institution_ministry_of_science", "science", "0.05"),
                                   ("institution_ministry_of_commerce", "commerce", "0.05"),
                                   ("institution_ministry_of_war", "command", "0.05")):
            self.assertIn(f"state_skill_{skill}_training_mult = {value}", _body("\n" + text, inst), inst)


def features(literacy, wealth, accepted=True, favored=False, serf=False):
    """One pop's features per worker, as te_demog_sk_walk_pop sums them."""
    out = dict.fromkeys(FEATURES, 0.0)
    out["lit_plain"] = literacy * (0.1 if serf else 1)
    if not serf:
        lit = max(literacy - 0.2, 0)
        out.update(lit_all=lit, wealth_over10=max(wealth - 10, 0) / 5, wealth_over5=max(wealth - 5, 0) / 10)
        if accepted:
            out.update(lit_acc=lit, wealth_acc=wealth / 20, lit_favored=lit if favored else 0)
    return out


def targets(pops, q=0.0, mu=None, k=None):
    """The six targets from (workforce, law multiplier, features) pops, as te_demog_sk_store_area takes them."""
    k, n = k or _constants(), sum(p[0] for p in pops)
    return {a: max(1 + q + (mu or {}).get(a, 0), 0) * sum(w * m * sum(c.get(x, 0) * f[x] for x in f) for w, m, f in pops) / n
            / k[f"te_demog_k_sk_u_{a}"] for a, c in _coefficients(k).items()}


def training(q, taught=0.0, people=1.0, k=None):
    """te_demog_sk_training: the qualifications modifiers' sum, its per-level part counted over the state's people."""
    k = k or _constants()
    per_head = taught / people
    return q - taught / k["te_demog_k_sk_taught"] + per_head / (1 + per_head / k["te_demog_k_sk_taught_max"])


def foreign_share(nets):
    """The share of its states' migration that crossed a country's border, signed (te_demog_sk_foreign_share)."""
    came, left = sum(n for n in nets if n > 0), -sum(n for n in nets if n < 0)
    return 0.0 if came == left else (came - left) / max(came, left)


def world(countries):
    """What a head of the world's migrants brings of one skill: (net migrants, skill, leavers' extra, arrivals' draw)."""
    left, came = [c for c in countries if c[0] < 0], [c for c in countries if c[0] > 0]
    stock = sum(-n * s * (1 + extra) for n, s, extra, _ in left)
    return stock / sum(-c[0] for c in left) * sum(c[0] for c in came) / sum(n * draw for n, _, _, draw in came)


def step(s, t, entry, mig=0.0, country=0.0, adult=0.02, land=0.0):
    """One skill's year; None is a state new to the skills, land the share of its people who came with land."""
    if s is None:
        return t
    s += (t - s) * (entry + (adult if t > s else 0))
    s += (t - s) * land
    return s + (country - s) * mig


def pool(states, rate=None):
    """One skill's national pool over (skill, workforce, skill the jobs call for) states, as te_demog_sk_pool_area."""
    rate = _constants()["te_demog_k_sk_pool"] if rate is None else rate
    called = sum(d for _, _, d in states)
    if called < 1:
        return [s for s, _, _ in states]
    per = sum(s * n for s, n, _ in states) / called
    return [s + rate * (d * per / n - s) for s, n, d in states]


def trained(skills, p, rise=0.0, k=None):
    k = k or _constants()
    return min(1, sum(w * skills[a] * k[f"te_demog_k_sk_u_{a}"] for a, w in _weights(k)[p].items()) / max(k[f"te_demog_k_sk_l_{p}"] * (1 + rise), 0.1))


class TestModel(unittest.TestCase):
    LITERATE = [(1000.0, 1.0, features(0.9, 15))]

    def test_steps(self):
        self.assertEqual(step(None, 0.8, 0.03), 0.8)
        self.assertAlmostEqual(step(0.5, 1.0, 0.03), 0.525)     # new workers and adults
        self.assertAlmostEqual(step(1.0, 0.5, 0.03), 0.985)     # new workers only
        self.assertAlmostEqual(step(1.0, 1.0, 0.03, mig=0.2, country=0.5), 0.9)
        self.assertAlmostEqual(step(1.0, 0.1, 0.0, land=1.0), 0.1)     # all its people new: as a new state
        self.assertAlmostEqual(step(1.0, 0.1, 0.0, land=0.5), 0.55)

    def test_a_neglected_skill_halves_in_a_generation(self):
        s, years = 1.0, 0
        while s > 0.5:
            s, years = step(s, 0.0, 0.025), years + 1
        self.assertIn(years, range(26, 30))

    def test_a_university_counts_over_the_states_people(self):
        """The same levels a head give the same training, whatever the state's size, and never more than the top."""
        def level(n, people, q=0.3, other=0.0):
            return training(other + n * q, n * q * 1.5e6, people)
        self.assertAlmostEqual(level(1, 0.65e6), level(60, 39e6))          # Vermont and California, 2026
        self.assertLess(level(60, 39e6), 0.6)                              # it was +1,800%
        self.assertAlmostEqual(level(0, 5e6, other=0.25), 0.25)            # laws keep their plain percentage
        self.assertAlmostEqual(level(2, 10e6, other=-0.2) - level(2, 10e6), -0.2)
        self.assertLess(level(50, 1e5), 3)
        self.assertGreater(level(3, 2e6), level(2, 2e6))
        self.assertAlmostEqual(level(1, 1.5e6, q=0.1), 0.1, delta=0.005)   # the average 1836 University's state

    def test_the_script_takes_it_so(self):
        values, effects = VALUES.read_text(encoding="utf-8-sig"), EFFECTS.read_text(encoding="utf-8-sig")
        body = re.sub(r"\s+", " ", _body(values, "te_demog_sk_training"))
        self.assertIn("subtract = { value = modifier:state_people_taught_add divide = { value = te_demog_k_sk_taught min = 1 } }", body)
        self.assertIn("add = te_demog_sk_taught", body)
        self.assertLess(effects.index("name = te_sk_training value = te_demog_sk_training"), effects.index("te_demog_sk_store_area = { A = letters }"))
        self.assertNotIn("modifier:state_pop_qualifications_mult", _body(effects, "te_demog_sk_store_area"))

    def test_serfs_learn_next_to_nothing(self):
        free, serf = targets([(1.0, 1.0, features(0.5, 8))]), targets([(1.0, 1.0, features(0.5, 8, serf=True))])
        for a in SKILLS:
            self.assertLess(serf[a], free[a] * 0.12, a)

    def test_schools_make_engineers(self):
        """Schools at level 9 quadruple Science, and engineers' trained share with it more than doubles."""
        none, full = targets(self.LITERATE), targets(self.LITERATE, mu={"science": 3})
        self.assertAlmostEqual(full["science"], none["science"] * 4)
        self.assertGreater(trained(full, "engineers"), 2 * trained(none, "engineers"))
        self.assertEqual(trained(full, "shopkeepers"), trained(none, "shopkeepers"))

    def test_scarcity_order(self):
        """In a literate state clerks are common, engineers and academics scarcer, officers and capitalists scarcest."""
        s = targets(self.LITERATE)
        q = {p: trained(s, p) for p in PROFESSIONS}
        self.assertGreater(q["clerks"], q["academics"])
        self.assertGreater(q["academics"], q["engineers"])
        self.assertGreater(q["engineers"], q["capitalists"])

    def test_the_pool_moves_skill_and_makes_none(self):
        states = [(0.8, 1000.0, 900.0), (0.8, 3000.0, 300.0), (0.3, 2000.0, 0.0)]
        after = pool(states)
        self.assertAlmostEqual(sum(s * n for s, (_, n, _) in zip(after, states)), sum(s * n for s, n, _ in states))
        self.assertGreater(after[0], 0.8)
        self.assertLess(after[1], 0.8)
        self.assertAlmostEqual(after[2], 0.3 * 0.99)     # no jobs that use it: gives its 1%, gets nothing
        self.assertEqual(pool([(0.5, 100.0, 40.0)]), [0.5])     # one state keeps what it has
        self.assertEqual(pool([(0.5, 100.0, 0.0), (0.2, 50.0, 0.0)]), [0.5, 0.2])

    def test_moves_inside_a_country_are_not_foreign(self):
        self.assertEqual(foreign_share([500, -500]), 0)
        self.assertEqual(foreign_share([500, 0]), 1)
        self.assertAlmostEqual(foreign_share([500, -300]), 0.4)
        self.assertAlmostEqual(foreign_share([300, -500]), -0.4)
        self.assertAlmostEqual(foreign_share([300, -500]) * -500, 200)     # the country's own net

    def test_the_world_pool_hands_out_what_a_head_of_leavers_brought(self):
        plain = [(-300, 0.2, 0, 1), (-100, 0.6, 0, 1), (250, 0.8, 0, 1), (150, 0.4, 0, 1)]
        self.assertAlmostEqual(world(plain), 0.3)
        choosy = plain[:2] + [(250, 0.8, 0, 1.5), (150, 0.4, 0, 1)]
        g = world(choosy)
        self.assertLess(g, 0.3)          # the other country's arrivals bring less
        self.assertGreater(g * 1.5, 0.3)
        self.assertAlmostEqual((250 * 1.5 * g + 150 * g) / 400, 0.3)

    def test_a_raised_level_leaves_fewer_trained(self):
        s = targets(self.LITERATE)
        self.assertAlmostEqual(trained(s, "clerks", rise=1.0), trained(s, "clerks") / 2)


if __name__ == "__main__":
    unittest.main()
