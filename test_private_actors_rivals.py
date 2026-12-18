"""Private Actors, pressure on a rival's holding (issue #2160; docs/superpowers/specs/2026-11-30-pa-rival-pressure-design.md;
docs/systems/mod_systems/private_actors.md § Rivals).

What is pinned here:

- the mechanism: pressure on a holding (te_pa_rv_<h>, four holdings) written only by te_pa_rv_set; the cap, the step,
  the fade and the floor worked from the parsed values; each pressable ceiling reads its own holding's pressure and
  nothing else's, the others none; pressure cleared with its holding and with its firm;
- who is a rival: another firm of the attacker's own country, a competitor, its supplier's cartel or the other side;
  a competitor (pa5) any firm whose type shares a building type with the attacker's that one of them works, checked
  against the generator's sectors (CompetitorTest);
- the four verbs: each a firm's own, after its ordinary moves, by its goal, at Boldness 0 (25 for the secret one),
  not retrenching, once a year whatever the kind, priced at a year's accrual (at least the floor) with a year's
  upkeep kept back, and never paid for where it would lower nothing;
- secrecy: the secret cartel's and the stirring's lines, their spends, the row; Stir Up Its Town's exposure;
- Leave Them Be, Favor's request (its price, its button, its term, no AI request);
- the rule off and on, the surfaces, the ledger codes (230-244), and no is_ai in a rule.

Run: .venv/bin/python -m pytest test_private_actors_rivals.py -q
"""

import re
import sys
import unittest
from pathlib import Path
from gui_test_helpers import pa_gui

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "scripts" / "generators"))

import gen_ai_probe  # noqa: E402

FX = "common/scripted_effects/te_pa_rivals_effects.txt"
TR = "common/scripted_triggers/te_pa_rivals_triggers.txt"
VA = "common/script_values/te_pa_rivals_values.txt"
FV_FX = "common/scripted_effects/te_pa_favor_effects.txt"
FV_TR = "common/scripted_triggers/te_pa_favor_triggers.txt"
FV_VA = "common/script_values/te_pa_favor_values.txt"
CORE = "common/scripted_effects/te_pa_core_effects.txt"
TRUST = "common/scripted_effects/te_pa_trust_effects.txt"
STRENGTH = "common/scripted_effects/te_pa_strength_effects.txt"
POLITICS = "common/scripted_effects/te_pa_politics_effects.txt"
ORGV = "common/scripted_effects/te_pa_orgv_effects.txt"
SGUIS = "common/scripted_guis/te_pa_sguis.txt"
CUSTOM_LOC = "common/customizable_localization/te_pa_custom_loc.txt"
WINDOW_VALUES = "common/script_values/te_pa_window_values.txt"
HOLDINGS = ("cartel", "press", "town", "lab")
CEILINGS = {
    "cartel": "common/script_values/te_pa_trust_values.txt",
    "press": "common/script_values/te_pa_politics_values.txt",
    "town": "common/script_values/te_pa_workforce_values.txt",
    "lab": "common/script_values/te_pa_tech_values.txt",
}
# verb: (goals, holding, ledger code, secret)
VERBS = {
    "undercut": ((1, 2, 5), "cartel", 230, False),
    "press_war": ((2, 5), "press", 232, False),  # and A Friendly Law and the willing, te_pa_rv_war_willing
    "hire_away": ((7,), "lab", 233, False),
    "stir_town": ((2, 5), "town", 234, True),
}


def read(rel) -> str:
    return (ROOT / rel).read_text(encoding="utf-8-sig")


def code(text: str) -> str:
    """The text without its comments (a quoted "#" kept)."""
    out = []
    for line in text.splitlines():
        quoted = False
        for i, ch in enumerate(line):
            if ch == '"':
                quoted = not quoted
            elif ch == "#" and not quoted:
                line = line[:i]
                break
        out.append(line)
    return "\n".join(out)


def blocks(text: str):
    """Each top-level `name = { ... }` block of a file: (name, body)."""
    for m in re.finditer(r"^(\w+) = \{", text, re.M):
        depth, i = 0, m.end() - 1
        while True:
            depth += {"{": 1, "}": -1}.get(text[i], 0)
            if depth == 0:
                break
            i += 1
        yield m.group(1), text[m.end():i]


def defs(*rels) -> dict:
    out = {}
    for rel in rels:
        for name, body in blocks(code(read(rel))):
            out[name] = body
    return out


def block(rel: str, name: str) -> str:
    got = defs(rel)
    if name not in got:
        raise AssertionError(f"no {name} block in {rel}")
    return got[name]


def flat(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def numbers(rel: str) -> dict:
    return {m.group(1): float(m.group(2)) for m in re.finditer(r"(?m)^(\w+) = (-?[\d.]+)\s*$", code(read(rel)))}


def all_script() -> dict:
    """Every script value, scripted trigger and scripted effect of the mod's te_pa_ files, by name."""
    out = {}
    for folder in ("common/script_values", "common/scripted_triggers", "common/scripted_effects"):
        for path in sorted((ROOT / folder).glob("te_pa_*.txt")):
            for name, body in blocks(code(path.read_text(encoding="utf-8-sig"))):
                out[name] = body
    return out


def reaches(name: str, script: dict) -> set:
    """Every te_pa_ name a definition reads, through the ones it reads."""
    seen, todo = set(), [name]
    while todo:
        for t in re.findall(r"\bte_pa_\w+", script.get(todo.pop(), "")):
            if t in script and t not in seen:
                seen.add(t)
                todo.append(t)
    return seen


NUM = re.compile(r"-?\d+(\.\d+)?$")


def ev(name: str, env: dict, script: dict, nums: dict) -> float:
    """A script value of the linear forms these files use (value, add, subtract, multiply, divide, min, max, round),
    a name in env standing for its value as given (a reader of a variable, or anything with a branch)."""
    if name in env:
        return env[name]
    if name in nums:
        return nums[name]
    body = script[name]
    # the top-level steps only (a nested block is a branch, which env must stand for)
    steps, depth = [], 0
    for tok in re.findall(r"\{|\}|\w+ = [\w.\-]+", body):
        if tok == "{":
            depth += 1
        elif tok == "}":
            depth -= 1
        elif depth == 0:
            k, v = tok.split(" = ")
            steps.append((k, v))
    out = 0.0
    for k, v in steps:
        if k == "round":
            out = float(round(out))
            continue
        x = float(v) if NUM.match(v) else ev(v, env, script, nums)
        if k == "value":
            out = x
        elif k == "add":
            out += x
        elif k == "subtract":
            out -= x
        elif k == "multiply":
            out *= x
        elif k == "divide":
            out /= x
        elif k == "min":
            out = max(out, x)
        elif k == "max":
            out = min(out, x)
        else:
            raise AssertionError(f"{name}: unexpected step {k}")
    return out


class MechanismTest(unittest.TestCase):
    """The state, its one writer, the cap, the step, the fade and the floor."""

    @classmethod
    def setUpClass(cls):
        cls.script = all_script()
        cls.nums = numbers(VA)

    def test_the_named_first_guesses(self):
        expect = {"te_pa_rv_cap": 30, "te_pa_rv_step": 10, "te_pa_rv_fade": 5, "te_pa_rv_floor": 10,
                  "te_pa_rv_bold_min": 0, "te_pa_rv_town_bold": 0.25, "te_pa_rv_cost_years": 1,
                  "te_pa_rv_cost_floor": 1000, "te_pa_rv_again_months": 12, "te_pa_rv_disc_months": 12,
                  "te_pa_rv_expose_conn": 10, "te_pa_rv_sympathy_conn": 10, "te_pa_rv_watch_line": 5}
        self.assertEqual({k: self.nums[k] for k in expect}, expect)
        text = read(VA)
        for m in re.finditer(r"^(te_pa_\w+) = (-?[\d.]+)$", text, re.M):
            above = text[:m.start()].rstrip("\n").split("\n")[-4:]
            with self.subTest(name=m.group(1)):
                self.assertTrue(any(line.startswith("#") and "first guess" in line.lower() for line in above), above)

    def test_only_the_writer_sets_pressure(self):
        found = set()
        for path in sorted((ROOT / "common").rglob("*.txt")):
            text = code(path.read_text(encoding="utf-8-sig"))
            if "te_pa_rv_" not in text:
                continue
            for name, body in blocks(text):
                if re.search(r"(set|change)_variable = \{ name = te_pa_rv_(cartel|press|town|lab|\$H\$) ", body):
                    found.add((path.name, name))
        self.assertEqual(found, {("te_pa_rivals_effects.txt", "te_pa_rv_set")})
        writer = flat(block(FX, "te_pa_rv_set"))
        # staged, tallied by its cause, written, and gone at 0 with its author and knownness
        self.assertLess(writer.index("name = te_pa_rv_old value = te_pa_rv_v_$H$"), writer.index("name = te_pa_rv_new"))
        self.assertIn("change_variable = { name = te_pa_rv_$H$_$WHY$_acc add = te_pa_rv_d_new }", writer)
        self.assertIn("te_pa_rv_drop = { H = $H$ }", writer)
        drop = flat(block(FX, "te_pa_rv_drop"))
        for var in ("te_pa_rv_$H$", "te_pa_rv_$H$_by", "te_pa_rv_$H$_known"):
            self.assertIn(f"te_pa_drop = {{ VAR = {var} }}", drop)
        # its callers: an attack's step and the turn's fade, nothing else
        calls = re.findall(r"te_pa_rv_set = \{ H = \$H\$ TO = (\w+) WHY = (\w+) \}", code(read(FX)))
        self.assertEqual(sorted(calls), [("te_pa_rv_after_fade", "fade"), ("te_pa_rv_after_step", "in")])

    def test_the_step_and_the_fade_hold_to_0_and_the_cap(self):
        def step(old):
            return ev("te_pa_rv_after_step", {"te_pa_rv_v_old": old}, self.script, self.nums)

        def fade(old):
            return ev("te_pa_rv_after_fade", {"te_pa_rv_v_old": old}, self.script, self.nums)

        self.assertEqual([step(p) for p in (0, 10, 25, 30)], [10, 20, 30, 30])
        self.assertEqual([fade(p) for p in (30, 10, 3, 0)], [25, 5, 0, 0])
        # an attack a year against the fade climbs 10, 15, 20, 25, 30 and stays: the cap holds; left alone, 30 is
        # gone in six years
        p, seen = 0.0, []
        for _ in range(6):
            p = step(p)
            seen.append(p)
            p = fade(p)
        self.assertEqual(seen, [10, 15, 20, 25, 30, 30])
        years = 0
        while p > 0:
            p, years = fade(p), years + 1
        self.assertEqual(years, 5)

    def test_the_floor_keeps_pressure_from_ending_a_holding(self):
        for bare, pressure, cut in ((40, 30, 30), (60, 30, 30), (40, 10, 10), (25, 30, 15), (10, 30, 0), (5, 20, 0),
                                    (100, 30, 30)):
            with self.subTest(bare=bare, pressure=pressure):
                for h in HOLDINGS:
                    env = {f"te_pa_{h}_ceiling_bare": bare, f"te_pa_rv_v_{h}": pressure}
                    got = ev(f"te_pa_rv_cut_{h}", env, self.script, self.nums)
                    self.assertEqual(got, cut)
                    ceiling = ev(f"te_pa_{h}_ceiling_value", env, self.script, self.nums)
                    self.assertEqual(ceiling, bare - cut)
                    self.assertGreaterEqual(ceiling, min(bare, self.nums["te_pa_rv_floor"]))

    def test_each_ceiling_reads_its_own_pressure_and_nothing_else(self):
        for h in HOLDINGS:
            with self.subTest(holding=h):
                body = flat(block(CEILINGS[h], f"te_pa_{h}_ceiling_value"))
                self.assertEqual(body, f"value = te_pa_{h}_ceiling_bare subtract = te_pa_rv_cut_{h}")
                read_ = {t for t in reaches(f"te_pa_{h}_ceiling_value", self.script) if t.startswith("te_pa_rv_")}
                self.assertEqual(read_, {f"te_pa_rv_cut_{h}", f"te_pa_rv_v_{h}", f"te_pa_rv_reach_{h}"})
                # the bare ceiling, which the reach reads, reads no pressure (no loop)
                self.assertFalse({t for t in reaches(f"te_pa_{h}_ceiling_bare", self.script)
                                  if t.startswith("te_pa_rv_")})
        for other in ("te_pa_reg_ceiling_value", "te_pa_found_ceiling_value", "te_pa_cn_ceiling_value",
                      "te_pa_ceiling_common"):
            with self.subTest(ceiling=other):
                self.assertFalse({t for t in reaches(other, self.script) if t.startswith("te_pa_rv_")})
        # the old shared slot is gone everywhere
        for folder in ("common", "gui", "localization"):
            for path in sorted((ROOT / folder).rglob("*.*")):
                if path.suffix in (".txt", ".gui", ".yml"):
                    with self.subTest(file=path.name):
                        self.assertNotRegex(path.read_text(encoding="utf-8-sig"), r"\bte_pa_ceiling_rivals\b")

    def test_the_fade_runs_at_the_targets_own_turn(self):
        turn = code(block(CORE, "te_pa_turn"))
        self.assertIn("te_pa_rv_fade_one = { H = cartel VERB = 236 }", turn)
        self.assertLess(turn.index("te_pa_rv_fade_one = { H = cartel VERB = 236 }"), turn.index("te_pa_act = yes"))
        rv_turn = flat(block("common/scripted_effects/te_pa_core_effects.txt", "te_pa_turn"))
        for h, verb in zip(HOLDINGS, range(236, 240)):
            self.assertIn(f"te_pa_rv_fade_one = {{ H = {h} VERB = {verb} }}", rv_turn)
            for why in ("in", "fade"):
                self.assertIn(f"te_pa_rv_tally = {{ K = rv_{h}_{why} }}", rv_turn)
        fade = flat(block(FX, "te_pa_rv_fade_one"))
        self.assertIn("te_pa_rv_set = { H = $H$ TO = te_pa_rv_after_fade WHY = fade }", fade)
        # a secret holding's fade writes no line (it would name the firm; pa7: a cartel is never one)
        self.assertIn("NOT = { te_pa_st_hidden = { H = $H$ } }", fade)

    def test_pressure_goes_with_its_holding_and_its_firm(self):
        drop = code(block(STRENGTH, "te_pa_strength_drop"))
        self.assertIn("te_pa_rv_drop = { H = $H$ }", drop)
        self.assertIn("te_pa_rv_clear = yes", code(block(CORE, "te_pa_clear_firm")))
        clear = flat(block(FX, "te_pa_rv_clear"))
        for h in HOLDINGS:
            self.assertIn(f"te_pa_rv_drop = {{ H = {h} }}", clear)
            self.assertIn(f"te_pa_rv_tally_drop = {{ H = {h} }}", clear)
            self.assertIn(f"te_pa_rv_unname = {{ H = {h} }}", clear)
        # every variable the rivals' effects set on a firm is dropped by the clear (the ledger's fields and the
        # writer's stage excepted)
        fx = code(read(FX))
        written = set(re.findall(r"set_variable = \{ name = (te_pa_rv_[\w$]+|te_pa_watch_rv\w*|te_pa_press_disc_month)",
                                 fx + code(read(POLITICS))))
        dropped = flat(clear + " " + block(FX, "te_pa_rv_tally_drop") + " " + block(FX, "te_pa_rv_drop")) + " "
        transient = {"te_pa_rv_old", "te_pa_rv_new", "te_pa_rv_w_s", "te_pa_rv_w_ceil"}
        for var in sorted(written - transient):
            if var.endswith("_acc") or "$WHY$" in var:
                continue
            as_h = re.sub(r"^te_pa_rv_(cartel|press|town|lab)_", "te_pa_rv_$H$_", var)
            with self.subTest(var=var):
                self.assertTrue(f"VAR = {var} " in dropped or f"VAR = {as_h} " in dropped, var)
        # a dissolved attacker is no longer named on the holdings it pressed, nor on their rows at once (the review's
        # finding 2: a row is written again only at its firm's next quarter), nor on the lines that name it
        unname = flat(block(FX, "te_pa_rv_unname"))
        self.assertIn("remove_variable = te_pa_rv_$H$_by", unname)
        self.assertIn("var:te_pa_row ?= { te_pa_drop = { VAR = te_pa_r_rv_$H$_by } }", unname)
        self.assertIn("set_variable = { name = te_pa_l_tgone value = 1 }", clear)
        self.assertIn("has_variable = te_pa_l_tgone", flat(block(CUSTOM_LOC, "te_pa_ledger_rv_target")))

    def test_no_drop_reads_a_holding_name_nothing_sets(self):
        # #2299: the engine lists every variable a script reads and nothing sets, at every launch. The regulator and the
        # foundation are never pressed, so their end drops only their figures; only the cartel's row reads a shown copy
        # of the year's pressure; an organization's holdings keep no shown copy of their author and no row copy.
        self.assertNotIn("te_pa_rv_drop", code(block(STRENGTH, "te_pa_strength_drop_figures")))
        trust = code(read(TRUST))
        for h in ("reg", "found"):
            self.assertNotIn(f"te_pa_strength_drop = {{ H = {h} }}", trust)
        self.assertNotIn("_in_shown", block(FX, "te_pa_rv_tally_drop"))
        self.assertIn("te_pa_drop = { VAR = te_pa_rv_cartel_in_shown }", flat(block(FX, "te_pa_rv_clear")))
        unname = flat(block(ORGV, "te_pa_orgv_unname"))
        self.assertNotIn("te_pa_rv_unname", unname)
        for h in ("org", "cell"):
            self.assertIn(f"te_pa_orgv_unname_one = {{ H = {h} }}", unname)
        one = flat(block(ORGV, "te_pa_orgv_unname_one"))
        self.assertIn("remove_variable = te_pa_rv_$H$_by", one)
        self.assertNotIn("_shown", one)
        self.assertNotIn("te_pa_r_rv_", one)


class RivalTest(unittest.TestCase):
    """Who is a rival: another firm of the attacker's own country, of one of three kinds."""

    def test_a_candidate_is_another_firm_with_a_record(self):
        cand = flat(block(TR, "te_pa_rv_candidate"))
        self.assertEqual(cand, "has_variable = te_pa_init NOT = { this = scope:te_pa_firm }")
        for kind in ("te_pa_rv_competitor", "te_pa_rv_supplier_cartel", "te_pa_rv_other_side_law",
                     "te_pa_rv_other_side_petition"):
            self.assertIn("te_pa_rv_candidate = yes", block(TR, kind))

    def test_the_three_kinds(self):
        # pa5: a competitor shares a building type (the generated test, CompetitorTest), no longer the main type alone
        self.assertEqual(flat(block(TR, "te_pa_rv_competitor")), "te_pa_rv_candidate = yes te_pa_gen_rv_shares = yes")
        tr = defs(TR)
        for target in ("te_pa_rv_undercut_target", "te_pa_rv_war_target", "te_pa_rv_hire_target", "te_pa_rv_stir_target"):
            with self.subTest(target=target):
                self.assertIn("te_pa_rv_competitor = yes", tr[target])
                self.assertNotIn("g_main", tr[target])
        # Favored's rival Standing still reads the same main building type (left alone: a balance change elsewhere)
        self.assertIn("te_pa_v_g_main >= te_pa_fr_g_main", flat(block(CORE, "te_pa_favored_rival_quarter")))
        self.assertIn("te_pa_cartel_makes_buyer_input = yes", block(TR, "te_pa_rv_supplier_cartel"))
        law = flat(block(TR, "te_pa_rv_other_side_law"))
        self.assertIn("enacting_any_law = yes", law)
        self.assertIn("te_pa_gen_side_enacting > 0 te_pa_rv_ref_stance < 0", law)
        self.assertIn("te_pa_gen_side_enacting < 0 te_pa_rv_ref_stance > 0", law)
        pt = flat(block(TR, "te_pa_rv_other_side_petition"))
        self.assertIn("te_pa_pt_running = yes", pt)
        self.assertIn("scope:te_pa_firm = { te_pa_rv_is_petitioner = yes } te_pa_pt_stance_value < 0", pt)

    def test_every_target_is_sought_in_the_attackers_own_country(self):
        trig = code(read(TR))
        for verb in VERBS:
            body = flat(block(TR, f"te_pa_can_{verb}_but_money"))
            with self.subTest(verb=verb):
                self.assertRegex(body, r"owner = \{ any_company = \{ te_pa_rv_\w+_target = yes \} \}")
        fx = code(read(FX)) + code(read(TRUST))      # the verbs' bodies are written into te_pa_act
        picks = re.findall(r"owner = \{\s*ordered_company = \{\s*limit = \{ (te_pa_rv_\w+_target) = yes \}", fx)
        self.assertEqual(sorted(picks), sorted(["te_pa_rv_undercut_target", "te_pa_rv_war_target",
                                                "te_pa_rv_hire_target", "te_pa_rv_stir_target"]))
        self.assertNotIn("every_country", trig + fx)
        self.assertNotIn("any_country", trig)


class CompetitorTest(unittest.TestCase):
    """pa5: a competitor is a firm whose type shares a building type with the attacker's that one of the two works
    (building_types, a flagship aside) and the other works or may extend into (extension_building_types too). The
    generated te_pa_gen_rv_shares is read back into a relation on the firm types and held to that rule, worked
    independently from the generator's sectors."""

    GEN_TR = "common/scripted_triggers/te_pa_gen_triggers.txt"

    @classmethod
    def setUpClass(cls):
        import gen_private_actors as gen

        cls.gen = gen
        state = gen.load_state(ROOT)
        cls.plan = gen.build_plan(state, ROOT)
        cls.data = gen.Data.from_state(state)
        cls.number = {s.company: cls.plan.type_index(s.company) for s in cls.plan.sectors}
        cls.sector = {s.company: s for s in cls.plan.sectors}
        text = code(read(cls.GEN_TR))
        sets = {}
        for m in re.finditer(r"^te_pa_gen_rv_(works|near)_(\w+) = \{\n\tOR = \{([^{}]*)\}\n\}", text, re.M):
            sets[(m.group(1), m.group(2))] = {int(n) for n in re.findall(r"var:te_pa_g_type \?= (\d+)", m.group(3))}
        cls.sets = sets
        shares = block(cls.GEN_TR, "te_pa_gen_rv_shares")
        cls.relation = {}
        for m in re.finditer(r"AND = \{ var:te_pa_g_type \?= (\d+) scope:te_pa_firm = \{ OR = \{([^{}]*)\} \} \}", shares):
            found = set()
            for kind, b in re.findall(r"te_pa_gen_rv_(works|near)_(\w+) = yes", m.group(2)):
                found |= sets[(kind, b)]
            cls.relation[int(m.group(1))] = found - {int(m.group(1))}

    def competes(self, a: str, t: str) -> bool:
        return self.number[t] in self.relation.get(self.number[a], set())

    def rule(self, a: str, t: str) -> bool:
        sa, st = self.sector[a], self.sector[t]
        pa, pt = set(sa.plain), set(st.plain)
        return bool(pa & (pt | set(st.extensions))) or bool(pt & (pa | set(sa.extensions)))

    def test_the_generated_relation_is_the_rule(self):
        self.assertGreater(len(self.relation), 300)
        wrong = [(a, t) for a in self.number for t in self.number
                 if a != t and self.competes(a, t) != self.rule(a, t)]
        self.assertEqual(wrong[:5], [])
        # symmetric: whichever firm's turn it is, the two are rivals or not alike
        for n, partners in self.relation.items():
            for m in partners:
                self.assertIn(n, self.relation.get(m, set()))
        # the generator's own reading (rival_partners, for the counts) says the same
        partners = self.gen.rival_partners(self.plan)
        for a, found in partners.items():
            self.assertEqual({self.number[t] for t in found}, self.relation.get(self.number[a], set()), a)

    def test_it_widens_the_main_building_type_and_skips_flagships(self):
        main = {}
        for s in self.plan.sectors:
            main.setdefault(s.main, []).append(s.company)
        same_main = [(a, t) for group in main.values() for a in group for t in group if a != t]
        self.assertTrue(same_main)
        for a, t in same_main:
            self.assertTrue(self.competes(a, t), (a, t))
        # the flagships (bg_company_buildings) are left out of both lists: no per-building test is of one (vanilla's
        # generic granary complex and textile depot each belong to two types, which share other buildings too)
        tested = {b for _kind, b in self.sets}
        self.assertTrue(tested)
        self.assertFalse({b for b in tested if self.data.is_flagship(f"building_{b}")})
        shared_flagships = [(a, t) for a in self.number for t in self.number if a < t
                            and (set(self.sector[a].buildings) - set(self.sector[a].plain))
                            & (set(self.sector[t].buildings) - set(self.sector[t].plain))]
        self.assertTrue(shared_flagships)
        for s in self.plan.sectors:
            self.assertFalse(set(s.extensions) & set(s.buildings), s.company)
            self.assertFalse([b for b in s.extensions if self.data.is_flagship(b)], s.company)

    def test_an_extension_counts_only_against_a_type_that_works_it(self):
        one_side = both_only = 0
        for a in self.number:
            for t in self.number:
                if a == t:
                    continue
                sa, st = self.sector[a], self.sector[t]
                if set(sa.extensions) & set(st.plain) and not set(sa.plain) & (set(st.plain) | set(st.extensions)):
                    one_side += 1
                    self.assertTrue(self.competes(a, t), (a, t))
                if set(sa.extensions) & set(st.extensions) and not self.rule(a, t):
                    both_only += 1
                    self.assertFalse(self.competes(a, t), (a, t))
        self.assertGreater(one_side, 0)
        self.assertGreater(both_only, 0)

    def test_the_play_test_pairs(self):
        # Items 390 and 393 name these, read from the generated file rather than the rule: the Hudson's Bay Company may
        # extend into the food industry Arthur Guinness works; Allatini Mills and the Ottoman Tobacco Company share
        # only the Integrated Biorefinery, an extension of both.
        for a, t in (("company_hbc", "company_guinness"), ("company_guinness", "company_hbc")):
            self.assertTrue(self.competes(a, t), (a, t))
        for a, t in (("company_allatini_mills", "company_ottoman_tobacco_regie"),
                     ("company_ottoman_tobacco_regie", "company_allatini_mills")):
            self.assertFalse(self.competes(a, t), (a, t))


class VerbTest(unittest.TestCase):
    """The four verbs: their users, their gates, their price, once a year."""

    @classmethod
    def setUpClass(cls):
        cls.script = all_script()
        cls.nums = numbers(VA)

    def test_each_verb_runs_after_the_ordinary_moves_and_marks_no_shortage(self):
        act = code(block(TRUST, "te_pa_act"))
        last = act.index("te_pa_do_open_concession = yes")
        for verb in VERBS:
            with self.subTest(verb=verb):
                gate = act.index(f"limit = {{ te_pa_can_{verb} = yes }}")
                self.assertLess(last, gate)
        # The review's finding 5 (2026-11-30): a firm presses a rival only with money it has no better use for, so no
        # rival verb marks the turn short of Funds anywhere, and nothing of the rivals' sets the mark, which would hold
        # back the turn's roll-over to points while the firm saved up for a press.
        effects = "\n".join(code(p.read_text(encoding="utf-8-sig"))
                            for p in sorted((ROOT / "common/scripted_effects").glob("te_pa_*.txt")))
        for verb in VERBS:
            with self.subTest(verb=verb):
                self.assertNotIn(f"te_pa_note_short = {{ VERB = {verb} }}", effects)
        for rel in (FX, TR, VA):
            self.assertNotIn("te_pa_short_of_funds", code(read(rel)))
        # The roll-over still waits only on the mark and retrenchment, so a press the firm can't afford leaves it be.
        rollover = flat(block(STRENGTH, "te_pa_strength_rollover"))
        self.assertIn("NOT = { has_variable = te_pa_short_of_funds } te_pa_retrenching = no", rollover)
        self.assertNotIn("te_pa_rv_", rollover)
        turn = code(block(CORE, "te_pa_turn"))
        self.assertLess(turn.index("te_pa_act = yes"), turn.index("te_pa_strength_rollover = yes"))

    def test_the_money_is_a_years_accrual_and_a_years_upkeep_kept(self):
        tr = defs(TR)
        for verb in VERBS:
            with self.subTest(verb=verb):
                self.assertEqual(flat(tr[f"te_pa_can_{verb}"]),
                                 f"te_pa_can_{verb}_but_money = yes te_pa_v_funds >= te_pa_rv_need_value")
                self.assertNotIn("te_pa_v_funds", tr[f"te_pa_can_{verb}_but_money"])
        for year, price in ((0, 1000), (400, 1000), (1000, 1000), (2500, 2500), (40000, 40000)):
            with self.subTest(funds_year=year):
                self.assertEqual(ev("te_pa_rv_cost_value", {"te_pa_funds_year": year}, self.script, self.nums), price)
        self.assertEqual(ev("te_pa_rv_need_value", {"te_pa_funds_year": 2500, "te_pa_st_reserve_value": 700},
                            self.script, self.nums), 3200)
        attack = flat(block(FX, "te_pa_rv_attack"))
        self.assertIn("te_pa_spend_funds = { AMOUNT = te_pa_rv_cost_value USE = secret }", attack)
        self.assertIn("te_pa_spend_funds = { AMOUNT = te_pa_rv_cost_value USE = rival }", attack)
        # paid first: pressure, the wait and the line only where the spend went through
        paid = attack[attack.index("limit = { var:te_pa_spent ?= 1 }"):]
        for after in ("te_pa_rv_set", "name = te_pa_rv_again", "te_pa_ledger_add_replacing"):
            self.assertIn(after, paid)
        # the year's use is tallied and reaches the row and the page
        self.assertIn("te_pa_tally_move = { K = out_rival }", code(block(CORE, "te_pa_tally_year")))
        self.assertIn("FROM = te_pa_out_rival_y TO = te_pa_r_out_rival", code(block(CORE, "te_pa_row_sync")))
        self.assertIn("te_pa_r_out_rival", pa_gui(ROOT))

    def test_every_attack_needs_boldness_no_retrenching_owned_funds_a_year_and_no_request(self):
        may = flat(block(TR, "te_pa_rv_may_press"))
        for need in ("te_pa_v_bold >= te_pa_rv_bold_min", "te_pa_retrenching = no",
                     "owner = { te_pa_private_ownership_ended = no }", "te_pa_wait_over = { VAR = te_pa_rv_again }",
                     "te_pa_fv_leaves_be = no"):
            self.assertIn(need, may)
        for verb in VERBS:
            with self.subTest(verb=verb):
                self.assertIn("te_pa_rv_may_press = yes", block(TR, f"te_pa_can_{verb}_but_money"))
        # once a year whatever the kind: the one wait, set at a paid attack, a year on
        self.assertEqual(flat(block(VA, "te_pa_rv_again_value")),
                         "value = te_history_month_index add = te_pa_rv_again_months")
        self.assertEqual(code(read(FX)).count("name = te_pa_rv_again value"), 1)

    def test_each_verbs_users_and_needs(self):
        tr = defs(TR)
        targets = {"undercut": "undercut", "press_war": "war", "hire_away": "hire", "stir_town": "stir"}
        for verb, (goals, h, _code, _secret) in VERBS.items():
            body = flat(tr[f"te_pa_can_{verb}_but_money"] + tr[f"te_pa_rv_{targets[verb]}_target"])
            with self.subTest(verb=verb):
                if goals:
                    for g in goals:
                        self.assertIn(f"var:te_pa_goal ?= {g}", body)
                self.assertIn(f"te_pa_rv_pressable = {{ H = {h} }}", body)
        # the attacker holds the means: a press for a press war (not discredited within the year), a laboratory to
        # hire into; a cartel member does not undercut its own good
        war = flat(tr["te_pa_can_press_war_but_money"])
        self.assertIn("te_pa_v_press > 0", war)
        self.assertIn("te_pa_rv_disc_since >= te_pa_rv_disc_months", war)
        self.assertIn("OR = { te_pa_rv_war_willing = yes var:te_pa_goal ?= 2 var:te_pa_goal ?= 5 }", war)
        # pa5: each reason only for the attacker that has it, the other side for the willing and a competitor for A
        # Protected Market and Dominance, under the same gates as before
        target = flat(tr["te_pa_rv_war_target"])
        self.assertIn("AND = { scope:te_pa_firm = { te_pa_rv_war_willing = yes } te_pa_rv_other_side = yes }", target)
        self.assertIn("AND = { scope:te_pa_firm = { OR = { var:te_pa_goal ?= 2 var:te_pa_goal ?= 5 } } "
                      "te_pa_rv_competitor = yes }", target)
        self.assertLess(target.index("te_pa_rv_pressable = { H = press }"), target.index("OR = {"))
        # the line's reason: the law or the petition where the attacker is willing for it, a competitor otherwise
        do = flat(block("common/scripted_effects/te_pa_trust_effects.txt", "te_pa_act"))
        self.assertIn("set_variable = { name = te_pa_rv_kind value = 1 } if = { limit = { te_pa_rv_war_willing = yes "
                      "scope:te_pa_rv_target = { te_pa_rv_other_side_law = yes } } set_variable = { name = te_pa_rv_kind "
                      "value = 3 } } else_if = { limit = { te_pa_rv_war_willing = yes scope:te_pa_rv_target = { "
                      "te_pa_rv_other_side_petition = yes } } set_variable = { name = te_pa_rv_kind value = 4 } }", do)
        cl = flat(block(CUSTOM_LOC, "te_pa_ledger_rv_why"))
        for kind in (1, 3, 4):
            self.assertIn(f"var:te_pa_l_rv_kind ?= {kind} }} localization_key = te_pa_ledger_rv_why_{kind}", cl)
        willing = flat(tr["te_pa_rv_war_willing"])
        self.assertIn("var:te_pa_goal ?= 4", willing)
        self.assertIn("te_pa_side_stance_size >= te_pa_side_weight_other", willing)
        self.assertIn("te_pa_pt_stance_size >= te_pa_side_weight_other", willing)
        self.assertIn("te_pa_v_lab > 0", flat(tr["te_pa_can_hire_away_but_money"]))
        self.assertIn("te_pa_rv_own_good_cartel = no", flat(tr["te_pa_rv_undercut_target"]))
        self.assertIn("te_pa_holds_harsh_town = yes", flat(tr["te_pa_rv_stir_target"]))
        self.assertIn("te_pa_v_bold >= te_pa_rv_town_bold", flat(tr["te_pa_can_stir_town_but_money"]))
        self.assertIn("name = te_pa_press_disc_month value = te_history_month_index",
                      flat(block(POLITICS, "te_pa_press_discredit_apply")))

    def test_no_attack_is_paid_for_where_it_would_not_bite(self):
        self.assertEqual(flat(block(TR, "te_pa_rv_pressable")),
                         "te_pa_rv_v_$H$ < te_pa_rv_reach_$H$ te_pa_v_$H$ > te_pa_rv_ceil_next_$H$")
        for h in HOLDINGS:
            with self.subTest(holding=h):
                self.assertEqual(flat(block(VA, f"te_pa_rv_ceil_next_{h}")),
                                 f"value = te_pa_{h}_ceiling_bare subtract = te_pa_rv_cut_next_{h}")
                self.assertEqual(flat(block(VA, f"te_pa_rv_cut_next_{h}")),
                                 f"value = te_pa_rv_v_{h} add = te_pa_rv_step max = te_pa_rv_reach_{h} min = 0")

        def pressable(bare, pressure, strength):
            env = {"te_pa_press_ceiling_bare": bare, "te_pa_rv_v_press": pressure}
            reach = ev("te_pa_rv_reach_press", env, self.script, self.nums)
            after = ev("te_pa_rv_ceil_next_press", env, self.script, self.nums)
            return pressure < reach and strength > after, after

        # (bare ceiling, pressure, strength) -> pressable, and the ceiling the press would leave
        cases = {
            (40, 0, 60): (True, 30),    # well above: the press deepens the wear
            (40, 0, 35): (True, 30),    # under its ceiling now, above the one the press leaves: it wears 5
            (40, 0, 30): (False, 30),   # would sit exactly at the lowered ceiling: nothing wears
            (40, 0, 5): (False, 30),    # the reviewer's case, a new press at 5: a year's accrual for nothing
            (40, 25, 12): (True, 10),   # the last 5 of the reach, to the floor
            (40, 29, 50): (True, 10),
            (40, 30, 50): (False, 10),  # at the cap: lowers nothing
            (25, 10, 14): (True, 10),
            (25, 15, 50): (False, 10),  # at its reach, the floor
            (10, 0, 50): (False, 10),   # a ceiling at the floor is never pressed
            (5, 0, 50): (False, 5),     # nor one under it
        }
        for (bare, pressure, strength), want in cases.items():
            with self.subTest(bare=bare, pressure=pressure, strength=strength):
                self.assertEqual(pressable(bare, pressure, strength), want)
        # The Watch line, which foretells one more press putting a holding above its ceiling, asks the same.
        self.assertIn("te_pa_rv_pressable = { H = $H$ }", flat(block(FX, "te_pa_rv_watch_try")))

    def test_an_ai_government_does_nothing_new_and_no_rule_reads_is_ai(self):
        for rel in (FX, TR, VA):
            with self.subTest(file=rel):
                self.assertNotIn("is_ai", code(read(rel)))
        ai = code(block(FV_FX, "te_pa_fv_ai_quarter"))
        self.assertNotIn("te_pa_fv_leave_until", ai)  # the AI never asks a firm to leave its rivals be
        self.assertNotIn("is_ai", flat(block(SGUIS, "te_pa_fv_leave_sgui")))


class SecrecyTest(unittest.TestCase):
    def test_the_lines_and_spends_of_each_attack(self):
        fx = code(read(FX)) + code(read(TRUST))      # the verbs' bodies are written into te_pa_act
        calls = re.findall(r"te_pa_rv_attack = \{ H = (\w+) VERB = (\d+) KNOWN = (\d) SECRET = (\w+) NAMED = (\w+) \}", fx)
        # pa7: a cartel is always known, so every undercut is open (230); the secret 231 is retired.
        self.assertEqual(sorted(calls), sorted([("cartel", "230", "1", "no", "yes"),
                                                ("press", "232", "1", "no", "yes"), ("lab", "233", "1", "no", "yes"),
                                                ("town", "234", "0", "yes", "yes")]))
        undercut = flat(block("common/scripted_effects/te_pa_trust_effects.txt", "te_pa_act"))
        self.assertIn("te_pa_rv_attack = { H = cartel VERB = 230", undercut)
        self.assertNotIn("te_pa_cartel_known", undercut)
        attack = flat(block(FX, "te_pa_rv_attack"))
        self.assertIn("set_variable = { name = te_pa_rv_$H$_known value = $KNOWN$ }", attack)
        self.assertIn("limit = { always = $NAMED$ } scope:te_pa_rv_target = { save_scope_as = te_pa_l_target }", attack)
        # The review's finding 4: a secret press writes a line of its own (a rewrite matches on the hidden author, so it
        # would tell the state the same unknown firm struck again); an open one rewrites its newest.
        self.assertIn("limit = { always = $SECRET$ } scope:te_pa_home = { te_pa_ledger_add = { VERB = $VERB$ KNOWN = $KNOWN$ } }"
                      " } else = { scope:te_pa_home = { te_pa_ledger_add_replacing = { VERB = $VERB$ KNOWN = $KNOWN$ } }",
                      attack)

    def test_the_secret_lines_name_no_reason_and_no_sum(self):
        loc = read("localization/english/te_miscellaneous_l_english.yml")
        lines = {m.group(1): m.group(2) for m in re.finditer(r'^ (te_pa_ledger_verb_23\d):0 "(.*)"$', loc, re.M)}
        self.assertNotIn("te_pa_ledger_verb_231", lines)  # pa7: retired with the secret undercut
        for n in (234,):
            with self.subTest(code=n):
                text = lines[f"te_pa_ledger_verb_{n}"]
                # the reason names the attacker's goal and the kind of rival; the sum is what it paid
                self.assertNotIn("te_pa_ledger_rv_why", text)
                self.assertNotIn("te_pa_l_size", text)
                self.assertNotIn("te_pa_l_actor", text)
        for n in (230, 232, 233):
            with self.subTest(code=n):
                self.assertIn("te_pa_ledger_rv_why", lines[f"te_pa_ledger_verb_{n}"])

    def test_the_row_shows_only_what_the_state_knows(self):
        prep = flat(block(FX, "te_pa_rv_row_prep"))
        # pa7: a cartel is always known, so its cut and pressure are copied as they stand, as the press's are.
        self.assertIn("name = te_pa_rv_cartel_cut_shown value = te_pa_rv_cut_cartel }", prep)
        self.assertIn("name = te_pa_rv_cartel_p_shown value = te_pa_rv_v_cartel }", prep)
        self.assertNotIn("te_pa_cartel_known", prep)
        by = flat(block(FX, "te_pa_rv_by_shown"))
        self.assertIn("NOT = { te_pa_st_hidden = { H = $H$ } }", by)
        self.assertIn("var:te_pa_rv_$H$_known ?= 1", by)
        self.assertIn("te_pa_rv_row_prep = yes", code(block(CORE, "te_pa_row_sync")))
        sync = code(block(CORE, "te_pa_row_sync"))
        for h in HOLDINGS:
            self.assertIn(f"FROM = te_pa_rv_{h}_by_shown TO = te_pa_r_rv_{h}_by", sync)
            self.assertNotIn(f"FROM = te_pa_rv_{h}_by TO", sync)
        # the Watch line foretells nothing of a secret holding
        self.assertIn("NOT = { te_pa_st_hidden = { H = $H$ } }", flat(block(FX, "te_pa_rv_watch_try")))

    def test_a_secret_stirring_is_rolled_for_and_its_exposure_costs(self):
        self.assertIn("chance = te_pa_rv_expose_value", code(block("common/scripted_effects/te_pa_core_effects.txt", "te_pa_turn")))
        roll = flat(block("common/scripted_effects/te_pa_core_effects.txt", "te_pa_turn"))
        self.assertIn("limit = { te_pa_rv_stirs_secretly = yes } random = { chance = te_pa_rv_expose_value", roll)
        self.assertEqual(flat(block(VA, "te_pa_rv_expose_value")), "value = te_pa_expose_chance_value round = yes min = 0")
        stirs = flat(block(TR, "te_pa_rv_stirs_secretly"))
        self.assertIn("var:te_pa_rv_town_known ?= 0", stirs)
        self.assertIn("var:te_pa_rv_town_by ?= scope:te_pa_rv_stirrer_t", stirs)
        expose = flat(block("common/scripted_effects/te_pa_core_effects.txt", "te_pa_turn"))
        for need in ("te_pa_ledger_reveal = { WHICH = rv }", "set_variable = { name = te_pa_rv_town_known value = 1 }",
                     "te_pa_conn_set = { TO = te_pa_conn_after_rv_sympathy WHY = ev }",
                     "te_pa_ledger_add = { VERB = 235 KNOWN = 1 }", "te_pa_exposure_costs = yes",
                     "te_pa_conn_set = { TO = te_pa_conn_after_rv_exposed WHY = ev }"):
            self.assertIn(need, expose)
        self.assertEqual(flat(block(TR, "te_pa_ledger_verb_of_rv")), "var:te_pa_l_verb ?= 234")
        # the exposure's Standing is the shared 15 (halved by its press, te_pa_stand_after_exposure)
        self.assertEqual(numbers("common/script_values/te_pa_trust_values.txt")["te_pa_expose_stand_loss"], 15)
        script, nums = all_script(), numbers(VA)
        self.assertEqual(ev("te_pa_conn_after_rv_exposed", {"te_pa_v_conn": 30}, script, nums), 20)
        self.assertEqual(ev("te_pa_conn_after_rv_exposed", {"te_pa_v_conn": 4}, script, nums), 0)
        self.assertEqual(ev("te_pa_conn_after_rv_sympathy", {"te_pa_v_conn": 95}, script, nums), 100)


class LeaveThemBeTest(unittest.TestCase):
    def test_its_price(self):
        script, nums = all_script(), numbers(FV_VA)
        for goal, griev, price in ((0, 0, 10), (5, 0, 20), (2, 0, 10), (0, 3, 13), (5, 10, 30), (0, 200, 100)):
            env = {"te_pa_fv_griev_against": griev * nums["te_pa_fv_griev_step"]}
            # the goal term is the one branch: stand for it
            env["te_pa_fv_leave_against"] = (nums["te_pa_fv_leave_goal"] if goal == 5 else 0) + env["te_pa_fv_griev_against"]
            with self.subTest(goal=goal, griev=griev):
                self.assertEqual(ev("te_pa_fv_price_leave", env, script, nums), price)
        self.assertIn("limit = { var:te_pa_goal ?= 5 } add = te_pa_fv_leave_goal", flat(block(FV_VA, "te_pa_fv_leave_against")))
        self.assertEqual((nums["te_pa_fv_leave_base"], nums["te_pa_fv_leave_years"]), (10, 5))

    def test_its_button_term_and_ends(self):
        sgui = flat(block(SGUIS, "te_pa_fv_leave_sgui"))
        self.assertIn("ai_is_valid = { always = no }", sgui)
        self.assertIn("is_valid = { te_pa_fv_can_leave_row = yes }", sgui)
        self.assertIn("save_scope_as = te_pa_home", sgui)
        row = flat(block(FV_TR, "te_pa_fv_can_leave_row"))
        for need in ("te_pa_sa_row_ours = yes", "te_pa_fv_owned_ok = yes", "text = te_pa_fv_leave_already_tt",
                     "te_pa_fv_affords = { PRICE = te_pa_fv_price_leave }"):
            self.assertIn(need, row)
        # The review's finding 6: greyed, each with its reason, where it could press no one now (as Back This Law is
        # where it would do nothing): Boldness under every verb's gate, or no verb by its goal nor by its press and stance.
        for text, trig in (("te_pa_fv_leave_bold_tt", "te_pa_rv_bold_enough"),
                           ("te_pa_fv_leave_verb_tt", "te_pa_rv_has_rival_verb")):
            self.assertIn(f"text = {text} scope:te_pa_row ?= {{ var:te_pa_r_firm ?= {{ {trig} = yes }} }}", row)
        self.assertEqual(flat(block(TR, "te_pa_rv_bold_enough")), "te_pa_v_bold >= te_pa_rv_bold_min")
        self.assertIn("te_pa_v_bold >= te_pa_rv_bold_min", flat(block(TR, "te_pa_rv_may_press")))
        verbs = flat(block(TR, "te_pa_rv_has_rival_verb"))
        users = set()
        for verb, (goals, _h, _code, _secret) in VERBS.items():
            users |= set(goals or ())
        users.add(4)  # Press War's own goal (te_pa_rv_war_willing)
        self.assertEqual({int(g) for g in re.findall(r"var:te_pa_goal \?= (\d)", verbs)}, users)
        self.assertIn("AND = { te_pa_v_press > 0 te_pa_rv_war_willing = yes }", verbs)
        req = flat(block(SGUIS, "te_pa_fv_leave_sgui"))
        self.assertLess(req.index("te_pa_fv_pay = { REQ = leave }"), req.index("name = te_pa_fv_leave_until"))
        self.assertIn("te_pa_fv_req_line = { VERB = 240 }", req)
        turn = flat(block(CORE, "te_pa_turn"))
        self.assertIn("te_pa_ledger_firm = { VERB = 241 }", turn)
        self.assertIn("has_variable = te_pa_fv_leave_until", turn)
        self.assertIn("te_pa_month_shift = { VAR = te_pa_fv_leave_until }", flat(block(FV_FX, "te_pa_favor_resume")))
        self.assertIn("te_pa_drop = { VAR = te_pa_fv_leave_until }", flat(block(FV_FX, "te_pa_favor_clear")))
        gui = pa_gui(ROOT)
        self.assertIn("GetScriptedGui('te_pa_fv_leave_sgui')", gui)
        self.assertIn("te_pa_fv_row_leave_left", gui)

    def test_its_text(self):
        loc = read("localization/english/te_miscellaneous_l_english.yml")
        lines = dict(re.findall(r'^ (te_pa_[\w]+):0 "(.*)"$', loc, re.M))
        # the term's years spliced from the value, never spelled
        for key in ("te_pa_ledger_verb_240", "te_pa_ledger_verb_241", "te_pa_fv_leave_does_tt"):
            with self.subTest(key=key):
                self.assertIn("ScriptValue('te_pa_fv_leave_years')", lines[key])
                self.assertNotRegex(lines[key], r"\bfive years\b")
        # the price's one goal term said plainly: Dominance alone raises it
        goal = lines["te_pa_fv_leave_t_goal_tt"]
        self.assertIn("$te_pa_goal_5$", goal)
        self.assertNotIn("hardest", goal)
        for key in ("te_pa_fv_leave_bold_tt", "te_pa_fv_leave_verb_tt"):
            self.assertIn(key, lines)
        # a card's hover suggests asking the author only where the card names one
        for h in HOLDINGS:
            with self.subTest(holding=h):
                tt = lines[f"te_pa_rv_card_{h}_tt"]
                self.assertNotIn("te_pa_fv_leave_btn", tt)
                self.assertIn(f"ScriptContainer.HasVariable('te_pa_r_rv_{h}_by'), ScriptContainer.MakeScope.Var("
                              f"'te_pa_r_rv_{h}_by').GetCompany.IsValid ), 'te_pa_rv_card_ask_tt', 'te_pa_empty'", tt)
        self.assertIn("$te_pa_fv_leave_btn$", lines["te_pa_rv_card_ask_tt"])


def bare_guarded_reads(body: str) -> set:
    """The variables a trigger's body guards with a top-level `has_variable` and also reads bare (`var:X`, not `var:X
    ?=`): under a negation (`= no`) the guard protects nothing, as a multi-child NOT reads every child."""
    top, depth = [], 0
    for line in body.split("\n"):
        if depth == 0:
            top.append(line)
        depth += line.count("{") - line.count("}")
    guards = set(re.findall(r"^\s*has_variable = (\w+)", "\n".join(top), re.M))
    return {g for g in guards if re.search(rf"\bvar:{g}\b(?!\s*\?=)", body)}


def fast_code(text: str) -> str:
    """Comments dropped, for the long scans (a quoted "#" in these files never sits before a comment)."""
    return re.sub(r'#[^"\n]*$', "", text, flags=re.M)


class GuardShapeTest(unittest.TestCase):
    """The review's finding 1: a scripted trigger called with "= no" is a negation, and a has_variable guard beside a
    bare read of the same variable protects nothing there (scripting_best_practices.md § "Write `NOR` or `NAND`, Never
    a Multi-Child `NOT`"). variable_guard_audit can't see through a scripted trigger call, so this test does, for the
    Favor and the rivals' triggers. te_pa_fv_eased and te_pa_fv_leaves_be were both of that shape."""

    def test_the_check_catches_the_old_shape(self):
        old = "\n\thas_variable = te_pa_fv_ease_until\n\tvar:te_pa_fv_ease_until > te_history_month_index\n"
        self.assertEqual(bare_guarded_reads(old), {"te_pa_fv_ease_until"})
        self.assertEqual(bare_guarded_reads("\n\thas_variable = x\n\tvar:x ?= 1\n"), set())

    def test_no_negated_favor_or_rivals_trigger_reads_beside_its_guard(self):
        negated = set()
        for folder in ("common", "events"):
            for path in sorted((ROOT / folder).rglob("te_pa_*.txt")):
                negated |= set(re.findall(r"\b(te_pa_\w+) = no\b", fast_code(path.read_text(encoding="utf-8-sig"))))
        checked = 0
        for rel in (FV_TR, TR, "common/scripted_triggers/te_pa_relief_triggers.txt"):
            for name, body in blocks(code(read(rel))):
                if name not in negated:
                    continue
                checked += 1
                with self.subTest(trigger=name):
                    self.assertEqual(bare_guarded_reads(body), set(), "read it through a guarded reader")
        self.assertGreaterEqual(checked, 4)
        for name in ("te_pa_fv_eased", "te_pa_fv_leaves_be"):
            self.assertIn(name, negated)
        self.assertEqual(flat(block(FV_TR, "te_pa_fv_eased")), "te_pa_fv_v_ease_until > te_history_month_index")
        self.assertEqual(flat(block(FV_TR, "te_pa_fv_leaves_be")), "te_pa_fv_v_leave_until > te_history_month_index")


class RuleTest(unittest.TestCase):
    def test_the_resume_moves_every_month_the_rivals_keep(self):
        self.assertIn("te_pa_month_shift = { VAR = te_pa_rv_again }", code(block(CORE, "te_pa_resume")))
        shifted = set(re.findall(r"te_pa_month_shift = \{ VAR = (\w+) \}",
                                 code(block("common/scripted_effects/te_pa_core_effects.txt", "te_pa_resume")) + code(block(FV_FX, "te_pa_favor_resume"))))
        # Every variable the rivals' effects store a month in (te_history_month_index, or a value made from it, as a
        # "not before" month is), found in the code rather than named: the rivals' file, the press's discredit and
        # Leave Them Be's request.
        script = all_script()

        def month_based(value: str) -> bool:
            return value == "te_history_month_index" or "te_history_month_index" in script.get(value, "")

        stored = set()
        bodies = code(read(FX)) + block(POLITICS, "te_pa_press_discredit_apply") + block(SGUIS, "te_pa_fv_leave_sgui")
        for name, value in re.findall(r"set_variable = \{ name = (\w+) value = (\w+) \}", bodies):
            if month_based(value):
                stored.add(name)
        self.assertEqual(stored, {"te_pa_rv_again", "te_pa_press_disc_month", "te_pa_fv_leave_until"})
        for var in sorted(stored):
            with self.subTest(var=var):
                self.assertIn(var, shifted)
        # pressure applies no modifier, so the teardown has nothing of it to remove
        self.assertNotIn("add_modifier", code(read(FX)))
        self.assertNotIn("te_pa_rv_", code(block(CORE, "te_pa_teardown")))


class SurfaceTest(unittest.TestCase):
    def test_the_card_line_the_hover_and_the_watch(self):
        gui = pa_gui(ROOT)
        self.assertIn('block "card_pressure" {}', gui)
        for h in HOLDINGS:
            with self.subTest(holding=h):
                # shown on the cut, so never "Ceiling -0"; names its author only while that company is valid
                self.assertIn(f"visible = \"[GreaterThan_CFixedPoint( ScriptContainer.GetVariableValue('te_pa_r_rv_{h}'), "
                              f"'(CFixedPoint)0' )]\"", gui)
                self.assertIn(f"[SelectLocalization( And( ScriptContainer.HasVariable('te_pa_r_rv_{h}_by'), "
                              f"ScriptContainer.MakeScope.Var('te_pa_r_rv_{h}_by').GetCompany.IsValid ), "
                              f"'te_pa_rv_card_{h}_named', 'te_pa_rv_card_{h}_unknown' )]", gui)
        self.assertEqual(gui.count('blockoverride "card_pressure"'), 4)
        loc = read("localization/english/te_miscellaneous_l_english.yml")
        self.assertIn(" te_pa_ledger_rv_named:0 \"[SelectLocalization( ScriptContainer.MakeScope.Var('te_pa_l_target')"
                      ".GetCompany.IsValid, 'te_pa_ledger_rv_name', 'te_pa_ledger_rv_gone' )]\"", loc)
        # the Funds section reads as read when the year's only spending was pressing a rival
        self.assertIn("AND = { has_variable = te_pa_r_out_rival var:te_pa_r_out_rival > 0 }",
                      flat(block(WINDOW_VALUES, "te_pa_page_funds_read")))
        self.assertIn("te_pa_r_watch_rv", flat(block(WINDOW_VALUES, "te_pa_page_watch_n")))
        self.assertIn("set_variable = { name = te_pa_watch_rv value = 0 }", code(block(CORE, "te_pa_watch_write")))
        self.assertIn('text = "te_pa_watch_rv"', gui)

    def test_the_ledger_codes(self):
        # the verbs' bodies are written into te_pa_act, the turn's and the resume's rivals steps into the chassis's
        fx = (code(read(FX)) + code(read(FV_FX)) + code(read(TRUST)) + code(read(CORE))
              + code(block(SGUIS, "te_pa_fv_leave_sgui")))
        # the rivals' reserved 230-244 (pa4's Favor requests hold 245-254 in the same Favor file)
        # pa7: 231, the secret undercut, is retired (a cartel is always known) and its line with it
        live = set(range(230, 242)) - {231}
        used = {int(v) for v in re.findall(r"VERB = (2(?:3\d|4[0-4]))\b", fx)}
        self.assertEqual(used, live)
        cl = read(CUSTOM_LOC)
        self.assertNotIn("te_pa_ledger_verb_231", cl)
        self.assertNotIn(231, gen_ai_probe.PA_LEDGER)
        for n in sorted(live):
            with self.subTest(code=n):
                self.assertIn(f"var:te_pa_l_verb ?= {n} }}\n\t\tlocalization_key = te_pa_ledger_verb_{n}", cl)
                self.assertIn(n, gen_ai_probe.PA_LEDGER)
        self.assertFalse({n for n in gen_ai_probe.PA_LEDGER if 242 <= n <= 244})


if __name__ == "__main__":
    unittest.main()
