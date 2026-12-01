"""Private Actors, pressure on a rival's holding (issue #2160; docs/superpowers/specs/2026-11-30-pa-rival-pressure-design.md;
docs/systems/mod_systems/private_actors.md § Rivals).

What is pinned here:

- the mechanism: pressure on a holding (te_pa_rv_<h>, four holdings) written only by te_pa_rv_set; the cap, the step,
  the fade and the floor worked from the parsed values; each pressable ceiling reads its own holding's pressure and
  nothing else's, the others none; pressure cleared with its holding and with its firm;
- who is a rival: another firm of the attacker's own country, a competitor, its supplier's cartel or the other side;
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
SGUIS = "common/scripted_guis/te_pa_sguis.txt"
CUSTOM_LOC = "common/customizable_localization/te_pa_custom_loc.txt"
WINDOW_VALUES = "common/script_values/te_pa_window_values.txt"
GUI = "gui/te_pa_widgets.gui"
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
    "press_war": (None, "press", 232, False),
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
        self.assertIn("te_pa_rv_turn = yes", turn)
        self.assertLess(turn.index("te_pa_rv_turn = yes"), turn.index("te_pa_act = yes"))
        rv_turn = flat(block(FX, "te_pa_rv_turn"))
        for h, verb in zip(HOLDINGS, range(236, 240)):
            self.assertIn(f"te_pa_rv_fade_one = {{ H = {h} VERB = {verb} }}", rv_turn)
            for why in ("in", "fade"):
                self.assertIn(f"te_pa_rv_tally = {{ K = rv_{h}_{why} }}", rv_turn)
        fade = flat(block(FX, "te_pa_rv_fade_one"))
        self.assertIn("te_pa_rv_set = { H = $H$ TO = te_pa_rv_after_fade WHY = fade }", fade)
        # a secret cartel's fade writes no line (it would name the firm)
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
        # a dissolved attacker is no longer named on the holdings it pressed, nor on the lines that name it
        self.assertIn("remove_variable = te_pa_rv_$H$_by", flat(block(FX, "te_pa_rv_unname")))
        self.assertIn("set_variable = { name = te_pa_l_tgone value = 1 }", clear)
        self.assertIn("has_variable = te_pa_l_tgone", flat(block(CUSTOM_LOC, "te_pa_ledger_rv_target")))


class RivalTest(unittest.TestCase):
    """Who is a rival: another firm of the attacker's own country, of one of three kinds."""

    def test_a_candidate_is_another_firm_with_a_record(self):
        cand = flat(block(TR, "te_pa_rv_candidate"))
        self.assertEqual(cand, "has_variable = te_pa_init NOT = { this = scope:te_pa_firm }")
        for kind in ("te_pa_rv_competitor", "te_pa_rv_supplier_cartel", "te_pa_rv_other_side_law",
                     "te_pa_rv_other_side_petition"):
            self.assertIn("te_pa_rv_candidate = yes", block(TR, kind))

    def test_the_three_kinds(self):
        comp = flat(block(TR, "te_pa_rv_competitor"))
        self.assertIn("te_pa_v_g_main >= te_pa_ref_g_main te_pa_v_g_main <= te_pa_ref_g_main", comp)
        self.assertIn("te_pa_v_g_main > 0", comp)
        self.assertIn("te_pa_cartel_makes_buyer_input = yes", block(TR, "te_pa_rv_supplier_cartel"))
        law = flat(block(TR, "te_pa_rv_other_side_law"))
        self.assertIn("enacting_any_law = yes", law)
        self.assertIn("te_pa_gen_stance_enacting > 0 te_pa_rv_ref_stance < 0", law)
        self.assertIn("te_pa_gen_stance_enacting < 0 te_pa_rv_ref_stance > 0", law)
        pt = flat(block(TR, "te_pa_rv_other_side_petition"))
        self.assertIn("te_pa_pt_running = yes", pt)
        self.assertIn("scope:te_pa_firm = { te_pa_rv_is_petitioner = yes } te_pa_pt_stance_value < 0", pt)

    def test_every_target_is_sought_in_the_attackers_own_country(self):
        trig = code(read(TR))
        for verb in VERBS:
            body = flat(block(TR, f"te_pa_can_{verb}_but_money"))
            with self.subTest(verb=verb):
                self.assertRegex(body, r"owner = \{ any_company = \{ te_pa_rv_\w+_target = yes \} \}")
        fx = code(read(FX))
        picks = re.findall(r"owner = \{\s*ordered_company = \{\s*limit = \{ (te_pa_rv_\w+_target) = yes \}", fx)
        self.assertEqual(sorted(picks), sorted(["te_pa_rv_undercut_target", "te_pa_rv_war_target",
                                                "te_pa_rv_hire_target", "te_pa_rv_stir_target"]))
        self.assertNotIn("every_country", trig + fx)
        self.assertNotIn("any_country", trig)


class VerbTest(unittest.TestCase):
    """The four verbs: their users, their gates, their price, once a year."""

    @classmethod
    def setUpClass(cls):
        cls.script = all_script()
        cls.nums = numbers(VA)

    def test_each_verb_runs_after_the_ordinary_moves_with_its_shortage_mark(self):
        act = code(block(TRUST, "te_pa_act"))
        last = act.index("te_pa_do_open_concession = yes")
        for verb in VERBS:
            with self.subTest(verb=verb):
                note = act.index(f"te_pa_note_short = {{ VERB = {verb} }}")
                gate = act.index(f"limit = {{ te_pa_can_{verb} = yes }}")
                self.assertLess(last, note)
                self.assertLess(note, gate)
                self.assertLess(gate, act.index(f"te_pa_do_{verb} = yes"))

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
        self.assertIn("te_pa_r_out_rival", read(GUI))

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
        self.assertIn("te_pa_rv_war_willing = yes", war)
        willing = flat(tr["te_pa_rv_war_willing"])
        self.assertIn("var:te_pa_goal ?= 4", willing)
        self.assertIn("te_pa_side_stance_size >= te_pa_side_weight_other", willing)
        self.assertIn("te_pa_pt_stance_size >= te_pa_side_weight_other", willing)
        self.assertIn("te_pa_v_lab > 0", flat(tr["te_pa_can_hire_away_but_money"]))
        self.assertIn("te_pa_rv_own_good_cartel = no", flat(tr["te_pa_rv_undercut_target"]))
        self.assertIn("te_pa_holds_harsh_town = yes", flat(tr["te_pa_rv_stir_target"]))
        self.assertIn("te_pa_v_bold >= te_pa_rv_town_bold", flat(tr["te_pa_can_stir_town_but_money"]))
        self.assertIn("name = te_pa_press_disc_month value = te_history_month_index",
                      flat(block(POLITICS, "te_pa_press_discredit")))

    def test_no_attack_is_paid_for_where_it_would_lower_nothing(self):
        self.assertEqual(flat(block(TR, "te_pa_rv_pressable")), "te_pa_rv_v_$H$ < te_pa_rv_reach_$H$")
        for bare, pressure, ok in ((40, 0, True), (40, 29, True), (40, 30, False), (25, 10, True), (25, 15, False),
                                   (10, 0, False)):
            with self.subTest(bare=bare, pressure=pressure):
                reach = ev("te_pa_rv_reach_press", {"te_pa_press_ceiling_bare": bare}, self.script, self.nums)
                self.assertEqual(pressure < reach, ok)

    def test_an_ai_government_does_nothing_new_and_no_rule_reads_is_ai(self):
        for rel in (FX, TR, VA):
            with self.subTest(file=rel):
                self.assertNotIn("is_ai", code(read(rel)))
        ai = code(block(FV_FX, "te_pa_fv_ai_quarter"))
        self.assertNotIn("te_pa_fv_req_leave", ai)
        self.assertNotIn("is_ai", flat(block(FV_FX, "te_pa_fv_req_leave")))


class SecrecyTest(unittest.TestCase):
    def test_the_lines_and_spends_of_each_attack(self):
        fx = code(read(FX))
        calls = re.findall(r"te_pa_rv_attack = \{ H = (\w+) VERB = (\d+) KNOWN = (\d) SECRET = (\w+) NAMED = (\w+) \}", fx)
        self.assertEqual(sorted(calls), sorted([("cartel", "230", "1", "no", "yes"), ("cartel", "231", "0", "yes", "no"),
                                                ("press", "232", "1", "no", "yes"), ("lab", "233", "1", "no", "yes"),
                                                ("town", "234", "0", "yes", "yes")]))
        # the open undercut only against a cartel the state knows
        undercut = flat(block(FX, "te_pa_do_undercut"))
        self.assertIn("limit = { scope:te_pa_rv_target = { var:te_pa_cartel_known ?= 1 } } te_pa_rv_attack = { H = cartel VERB = 230",
                      undercut)
        attack = flat(block(FX, "te_pa_rv_attack"))
        self.assertIn("set_variable = { name = te_pa_rv_$H$_known value = $KNOWN$ }", attack)
        self.assertIn("te_pa_ledger_add_replacing = { VERB = $VERB$ KNOWN = $KNOWN$ }", attack)
        self.assertIn("limit = { always = $NAMED$ } scope:te_pa_rv_target = { save_scope_as = te_pa_l_target }", attack)

    def test_the_row_shows_only_what_the_state_knows(self):
        prep = flat(block(FX, "te_pa_rv_row_prep"))
        self.assertIn("name = te_pa_rv_cartel_cut_shown value = te_pa_rv_cut_cartel_shown", prep)
        self.assertIn("var:te_pa_cartel_known ?= 1", flat(block(VA, "te_pa_rv_cut_cartel_shown")))
        self.assertIn("var:te_pa_cartel_known ?= 1", flat(block(VA, "te_pa_rv_p_cartel_shown")))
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
        self.assertIn("te_pa_rv_expose_roll = yes", code(block(TRUST, "te_pa_expose_rolls")))
        roll = flat(block(FX, "te_pa_rv_expose_roll"))
        self.assertIn("limit = { te_pa_rv_stirs_secretly = yes } random = { chance = te_pa_rv_expose_value", roll)
        self.assertEqual(flat(block(VA, "te_pa_rv_expose_value")), "value = te_pa_expose_chance_value round = yes min = 0")
        stirs = flat(block(TR, "te_pa_rv_stirs_secretly"))
        self.assertIn("var:te_pa_rv_town_known ?= 0", stirs)
        self.assertIn("var:te_pa_rv_town_by ?= scope:te_pa_rv_stirrer_t", stirs)
        expose = flat(block(FX, "te_pa_rv_expose_stir"))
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
        self.assertIn("te_pa_fv_req_leave = yes", sgui)
        row = flat(block(FV_TR, "te_pa_fv_can_leave_row"))
        for need in ("te_pa_sa_row_ours = yes", "te_pa_fv_owned_ok = yes", "text = te_pa_fv_leave_already_tt",
                     "te_pa_fv_affords = { PRICE = te_pa_fv_price_leave }"):
            self.assertIn(need, row)
        req = flat(block(FV_FX, "te_pa_fv_req_leave"))
        self.assertLess(req.index("te_pa_fv_pay = { REQ = leave }"), req.index("name = te_pa_fv_leave_until"))
        self.assertIn("te_pa_fv_req_line = { VERB = 240 }", req)
        self.assertIn("te_pa_ledger_firm = { VERB = 241 }", flat(block(FV_FX, "te_pa_fv_leave_turn")))
        self.assertIn("te_pa_fv_leave_turn = yes", flat(block(FX, "te_pa_rv_turn")))
        self.assertIn("te_pa_month_shift = { VAR = te_pa_fv_leave_until }", flat(block(FV_FX, "te_pa_favor_resume")))
        self.assertIn("te_pa_drop = { VAR = te_pa_fv_leave_until }", flat(block(FV_FX, "te_pa_favor_clear")))
        gui = read(GUI)
        self.assertIn("GetScriptedGui('te_pa_fv_leave_sgui')", gui)
        self.assertIn("te_pa_fv_row_leave_left", gui)


class RuleTest(unittest.TestCase):
    def test_the_resume_moves_every_month_the_rivals_keep(self):
        self.assertIn("te_pa_rv_resume = yes", code(block(CORE, "te_pa_resume")))
        resume = flat(block(FX, "te_pa_rv_resume"))
        for var in ("te_pa_rv_again", "te_pa_press_disc_month"):
            self.assertIn(f"te_pa_month_shift = {{ VAR = {var} }}", resume)
        # pressure applies no modifier, so the teardown has nothing of it to remove
        self.assertNotIn("add_modifier", code(read(FX)))
        self.assertNotIn("te_pa_rv_", code(block(CORE, "te_pa_teardown")))


class SurfaceTest(unittest.TestCase):
    def test_the_card_line_the_hover_and_the_watch(self):
        gui = read(GUI)
        self.assertIn('block "card_pressure" {}', gui)
        for h in HOLDINGS:
            with self.subTest(holding=h):
                self.assertIn(f"te_pa_r_rv_{h}_p", gui)
                self.assertIn(f"'te_pa_rv_card_{h}_named', 'te_pa_rv_card_{h}_unknown'", gui)
        self.assertEqual(gui.count('blockoverride "card_pressure"'), 4)
        self.assertIn("te_pa_r_watch_rv", flat(block(WINDOW_VALUES, "te_pa_page_watch_n")))
        self.assertIn("te_pa_rv_watch_write = yes", code(block(CORE, "te_pa_watch_write")))
        self.assertIn('text = "te_pa_watch_rv"', gui)

    def test_the_ledger_codes(self):
        fx = code(read(FX)) + code(read(FV_FX))
        used = {int(v) for v in re.findall(r"VERB = (2[34]\d)\b", fx)}
        self.assertEqual(used, set(range(230, 242)))
        cl = read(CUSTOM_LOC)
        for n in range(230, 242):
            with self.subTest(code=n):
                self.assertIn(f"var:te_pa_l_verb ?= {n} }}\n\t\tlocalization_key = te_pa_ledger_verb_{n}", cl)
                self.assertIn(n, gen_ai_probe.PA_LEDGER)
        self.assertFalse({n for n in gen_ai_probe.PA_LEDGER if 242 <= n <= 244})


if __name__ == "__main__":
    unittest.main()
