"""Private Actors organizations, slice A2b: an organization's petitions, the law pledge, the talks, Call Off the Strike and
the Union's two armed verbs (docs/superpowers/specs/2026-12-01-pa-organizations-design.md § 10.2, § 10.3, § 10.4,
§ 10.8, § 21.5, § 21.17; private_actors.md § Organizations).

Each figure is evaluated from the script (te_pa_org_pt_values.txt, te_pa_orgv_values.txt and the values they read, by
test_pa_osa's evaluator) and held to a Python model written from the design's figures, so a play-test that moves one
hears of it here. Pinned:

- the Demand's law list: append-only (a save holds a law's number), each law real; the Union's five in a labor group
  its ideology approves of, each later one approved by a hosted type's movement ideology (its `ideology` or a core
  ideology its definition sets), and every law another hosted type wants listed, the groups that act by kind of
  people included (the owner, 2026-12-04: a law names no people, so a Demand for one targets nobody), with the
  direction each kind of movement pushes read from its ideology; the generated reading names each in order;
- the petition's kind on the firms' frame: its own code (7), its own country references (no firm reader compares a
  movement with a company), the frame's steps branch on them, and the firms' six kinds are untouched;
- an AI government's answer (the lean) for each ask, and that it never pledges a law its governing groups do not want;
- the talks' asks, sizes and order, a counter's price and the answer after it, and the AI's choice;
- Call Off the Strike's price and limits; Sabotage's cut and Assassinate's chance; how often each can come;
- the ledger codes' lines and the self-check's two answers;
- its secret campaign money (past Moderate, on its own record, rolled at its turn; the firms' rule untouched);
- the shared requests' prices, gates and spends, and that the firms' pick takes them only as new branches;
- the notices' and events' name: the organization's own, never "the organization of the <movement>".

Run: .venv/bin/python -m pytest test_pa_org_pt.py -q
"""

import itertools
import math
import re
import unittest
from pathlib import Path

import test_pa_osa as osa
from test_pa_org import block, cfg, items, parse, text

ROOT = Path(__file__).resolve().parent

PT_VALUES = "common/script_values/te_pa_org_pt_values.txt"
PT_TRIGGERS = "common/scripted_triggers/te_pa_org_pt_triggers.txt"
PT_EFFECTS = "common/scripted_effects/te_pa_org_pt_effects.txt"
ORGV_VALUES = "common/script_values/te_pa_orgv_values.txt"
ORGV_TRIGGERS = "common/scripted_triggers/te_pa_orgv_triggers.txt"
ORGV_EFFECTS = "common/scripted_effects/te_pa_orgv_effects.txt"
OSA_EFFECTS = "common/scripted_effects/te_pa_osa_effects.txt"
MOVES_EFFECTS = "common/scripted_effects/te_pa_moves_effects.txt"
MOVES_VALUES = "common/script_values/te_pa_moves_values.txt"
MOVES_TRIGGERS = "common/scripted_triggers/te_pa_moves_triggers.txt"
EVENTS = "events/te_pa_org_events.txt"
LOC_MISC = "localization/english/te_miscellaneous_l_english.yml"
LOC_EVENTS = "localization/english/te_events_l_english.yml"
LOC_NOTES = "localization/english/te_notifications_l_english.yml"

# The list as this slice shipped it: a later slice appends, never reorders or removes (a record keeps the number).
SHIPPED_DEMAND_LAWS = ("law_worker_protections", "law_compulsory_primary_school", "law_right_to_associate",
                       "law_factory_councils", "law_pro_labor_ministry_of_labor")

_CACHE: dict = {}


def values() -> dict:
    if "v" not in _CACHE:
        merged = dict(osa.values())
        for rel in (ORGV_VALUES, PT_VALUES, "common/script_values/te_pa_org_values.txt"):
            merged.update(parse(rel))
        _CACHE["v"] = merged
    return _CACHE["v"]


class PtEval(osa.OsaEval):
    def __init__(self, env: dict, laws=()):
        super().__init__(env, laws)
        self.values = values()


def val(name: str, env=None) -> float:
    return PtEval(dict(env or {})).value(name)


def fig(name: str) -> float:
    return float(values()[name][1])


def clamp(x, lo, hi):
    return max(lo, min(hi, x))


def one_line(rel: str, name: str) -> str:
    return re.sub(r"\s+", " ", block(rel, name))


# ---------------------------------------------------------------------------
# The Demand's laws (§ 21.5)
# ---------------------------------------------------------------------------


def labor_ideology_stances() -> dict:
    """The mod's ideology_labor_movement (REPLACE: in common/ideologies/modified.txt): law -> stance."""
    src = text("common/ideologies/modified.txt")
    m = re.search(r"^REPLACE:ideology_labor_movement = \{(.*?)^\}", src, re.M | re.S)
    assert m, "no ideology_labor_movement"
    out = {}
    for group, body in re.findall(r"(lawgroup_\w+) = \{([^{}]*)\}", m.group(1)):
        for law, stance in re.findall(r"(law_[\w-]+) = (\w+)", body):
            out[law] = (group, stance)
    return out


def law_groups() -> dict:
    """Every law, vanilla's and the mod's, to its group."""
    if "groups" not in _CACHE:
        import test_pa_org as org
        data = org.gen.Data.from_state(org.gen.load_state(ROOT))
        _CACHE["data"] = data
        laws = org.gen.load_state(ROOT).get_data("Laws")
        _CACHE["groups"] = {law: org.gen._unwrap(org.gen._body(laws, law).get("group")) for law in laws}
    return _CACHE["groups"]


def movement_ideologies(movement: str) -> list:
    """A movement type's ideologies: its `ideology`, then each core ideology its definition sets at creation
    (`set_core_ideology` in its `on_created`: vanilla's cultural minority picks one of four pluralist ideologies, one a
    citizenship law, by how close its culture is to the country's primary cultures)."""
    import test_pa_org as org
    law_groups()
    body = org.gen._body(_CACHE["data"].political_movements, movement)
    out = [org.gen._unwrap(body.get("ideology"))]
    for found in org.gen._keys_deep(body, "set_core_ideology"):
        out += [name for name in org.gen._names(found) if name not in out]
    return out


def ideology_stances(ideology: str) -> dict:
    """An ideology's law stances: law -> stance."""
    import test_pa_org as org
    law_groups()
    out = {}
    for key, body in org.gen._body(_CACHE["data"].ideologies, ideology).items():
        if key.startswith("lawgroup_"):
            out.update({law: org.gen._unwrap(stance) for law, stance in org.gen._unwrap(body).items()})
    return out


def hosted_ideology_wants(movements=None) -> set:
    """The laws a hosted organization type's movement ideologies (movement_ideologies) approve or strongly approve."""
    out = set()
    for movement in movements or cfg.MA_HOSTED:
        for ideology in movement_ideologies(movement):
            out |= {law for law, stance in ideology_stances(ideology).items()
                    if stance in ("approve", "strongly_approve")}
    return out


class DemandLawsTest(unittest.TestCase):
    def test_append_only(self):
        self.assertEqual(tuple(cfg.ORG_DEMAND_LAWS[:len(SHIPPED_DEMAND_LAWS)]), SHIPPED_DEMAND_LAWS)
        self.assertEqual(len(set(cfg.ORG_DEMAND_LAWS)), len(cfg.ORG_DEMAND_LAWS))

    def test_each_is_a_labor_law_the_union_wants(self):
        # the Union's five, as slice A2b shipped them
        stances = labor_ideology_stances()
        laws = osa.law_names()
        for law in SHIPPED_DEMAND_LAWS:
            with self.subTest(law=law):
                self.assertIn(law, laws)
                group, stance = stances[law]
                self.assertIn(group, cfg.LABOR_LAW_GROUPS)
                self.assertIn(stance, ("approve", "strongly_approve"))

    def test_each_later_one_is_wanted_by_a_hosted_type(self):
        # slice B's: each law some hosted type's movement ideology approves or strongly approves (§ 21.5)
        wanted = hosted_ideology_wants()
        laws = osa.law_names()
        for law in cfg.ORG_DEMAND_LAWS[len(SHIPPED_DEMAND_LAWS):]:
            with self.subTest(law=law):
                self.assertIn(law, laws)
                self.assertIn(law, wanted)

    def test_every_law_a_hosted_type_wants_is_listed(self):
        # The owner, 2026-12-04: no rule may keep an organization from asking for a general law; the identity rule is
        # that nothing targets a specific ethnic or religious group. So every law a hosted type other than the Union
        # wants is listed, in every group; the Union's are its labor groups' (slice A2b's rule, § 21.5).
        groups = law_groups()
        union = {law for law in hosted_ideology_wants(["movement_labor"]) if groups.get(law) in cfg.LABOR_LAW_GROUPS}
        others = hosted_ideology_wants([m for m in cfg.MA_HOSTED if m != "movement_labor"])
        listed = set(cfg.ORG_DEMAND_LAWS)
        self.assertEqual(sorted((union | others) - listed), [])
        # and no group is held out of the list again
        self.assertFalse(hasattr(cfg, "ORG_DEMAND_KIND_GROUPS"))

    def test_the_identity_groups_are_open_both_ways(self):
        # citizenship, church and state, minority rights and language policy: the wider law and the narrower one
        groups = law_groups()
        listed = set(cfg.ORG_DEMAND_LAWS)
        for group, wider, narrower in (
                ("lawgroup_citizenship", "law_multicultural", "law_ethnostate"),
                ("lawgroup_church_and_state", "law_total_separation", "law_state_religion"),
                ("lawgroup_minority_rights", "law_minority_rights_protection", "law_minority_rights_violent_hostility"),
                ("lawgroup_language_policy", "law_multilingual_federalism", "law_linguistic_purity")):
            with self.subTest(group=group):
                self.assertEqual((groups[wider], groups[narrower]), (group, group))
                self.assertIn(wider, listed)
                self.assertIn(narrower, listed)

    def test_the_direction_is_the_movements_ideology(self):
        # Which law a movement most desires is the engine's reading of its ideology (most_desired_law), so the
        # direction an organization pushes is its movement's: no table here picks it, and none names a people.
        good = ("approve", "strongly_approve")
        bad = ("disapprove", "strongly_disapprove")
        # the cultural minority: each of its four core ideologies wants a citizenship law wider than Ethnostate, and
        # Minority Protection, and opposes Ethnostate (the last of them, a culture far from the country's, Multicultural)
        cores = movement_ideologies("movement_cultural_minority")
        self.assertEqual([c for c in cores if c.startswith("ideology_pluralist_movement_")],
                         [f"ideology_pluralist_movement_{n}" for n in range(1, 5)])
        for ideology in cores:
            stances = ideology_stances(ideology)
            with self.subTest(ideology=ideology):
                self.assertIn(stances["law_ethnostate"], bad)
                self.assertIn(stances["law_minority_rights_protection"], good)
                self.assertTrue(any(stances.get(law) in good for law in (
                    "law_national_supremacy", "law_racial_segregation", "law_cultural_exclusion", "law_multicultural")))
        self.assertIn(ideology_stances("ideology_pluralist_movement_4")["law_multicultural"], good)
        # the supremacists: Ethnostate, against Multicultural and against Minority Protection
        for movement in ("movement_cultural_majority", "movement_fascist"):
            stances = ideology_stances(movement_ideologies(movement)[0])
            with self.subTest(movement=movement):
                self.assertIn(stances["law_ethnostate"], good)
                self.assertIn(stances["law_multicultural"], bad)
                self.assertIn(stances["law_minority_rights_protection"], bad)
        # a religious minority: the state out of religion; the Carlists and the Legitimists: a state religion
        stances = ideology_stances(movement_ideologies("movement_religious_minority")[0])
        self.assertIn(stances["law_total_separation"], good)
        self.assertIn(stances["law_state_religion"], bad)
        for movement in ("movement_carlist", "movement_legitimist"):
            with self.subTest(movement=movement):
                self.assertIn(ideology_stances(movement_ideologies(movement)[0])["law_state_religion"], good)
        # a slave revolt: slavery banned and Multicultural; the pro-slavery movement: slavery
        stances = ideology_stances(movement_ideologies("movement_slave_revolt")[0])
        self.assertIn(stances["law_slavery_banned"], good)
        self.assertIn(stances["law_multicultural"], good)
        self.assertIn(ideology_stances(movement_ideologies("movement_pro_slavery")[0])["law_slave_trade"], good)

    def test_no_demand_reading_names_a_people(self):
        # the generated reading picks the Demand by the movement's most desired law alone: no culture, religion or
        # acceptance is read in it (pa_identity_audit reads it too, as every definition the verbs reach)
        gen = block("common/script_values/te_pa_gen_values.txt", "te_pa_gen_od_law_n")
        self.assertIn("most_desired_law ?= {", gen)
        reads = re.sub(r"law_type:law_[\w-]+", "", gen)  # a law's own name may hold a word (law_state_religion)
        self.assertIsNone(re.search(r"\b(?:cu|rel):|culture|religion|acceptance|homeland", reads))

    def test_the_generated_reading_numbers_them_in_order(self):
        gen = block("common/script_values/te_pa_gen_values.txt", "te_pa_gen_od_law_n")
        got = re.findall(r"this = law_type:(law_[\w-]+) \} add = (\d+)", gen)
        self.assertEqual(got, [(law, str(n)) for n, law in enumerate(cfg.ORG_DEMAND_LAWS, 1)])

    def test_the_demand_pressure_needs_a_listed_law(self):
        # § 10.6's Demand reads 0 where its movement's most desired law is not one it may petition for
        body = one_line(ORGV_VALUES, "te_pa_p_o_demand_value")
        self.assertIn("te_pa_gen_od_law_n > 0", body)


# ---------------------------------------------------------------------------
# The petition's kind on the firms' frame (§ 10.4, § 21.5)
# ---------------------------------------------------------------------------


class KindTest(unittest.TestCase):
    def test_its_own_code(self):
        self.assertEqual(fig("te_pa_move_code_org"), 7)
        firms = {k: v for k, (_o, v) in parse(MOVES_VALUES).items() if k.startswith("te_pa_move_code_")}
        self.assertNotIn("te_pa_move_code_org", firms)
        self.assertNotIn("7", {str(v) for v in firms.values()})

    def test_its_own_references(self):
        # no firm reader of te_pa_move_firm / te_pa_move_cand ever holds a movement: the petition is te_pa_move_org,
        # the candidate te_pa_move_ocand, and nothing here writes the firms' two
        for rel in (PT_EFFECTS, OSA_EFFECTS, ORGV_EFFECTS):
            src = text(rel)
            with self.subTest(file=rel):
                self.assertNotRegex(src, r"name = te_pa_move_(firm|cand) ")
        declare = one_line(PT_EFFECTS, "te_pa_org_pt_declare")
        self.assertIn("name = te_pa_move_org value = var:te_pa_move_ocand", declare)
        self.assertIn("name = te_pa_move_kind value = te_pa_move_code_org", declare)

    def test_the_frame_branches_on_them(self):
        self.assertIn("te_pa_org_pt_none = yes", one_line(MOVES_TRIGGERS, "te_pa_move_slot_open"))
        self.assertIn("NOT = { has_variable = te_pa_move_org }", one_line(PT_TRIGGERS, "te_pa_org_pt_none"))
        self.assertIn("has_variable = te_pa_move_org } te_pa_org_pt_monthly = yes",
                      one_line(MOVES_EFFECTS, "te_pa_move_monthly"))
        self.assertIn("has_variable = te_pa_move_ocand } te_pa_org_pt_settle = yes",
                      one_line(MOVES_EFFECTS, "te_pa_move_settle"))
        self.assertIn("te_pa_move_org", one_line(MOVES_EFFECTS, "te_pa_move_clear"))
        for var in ("te_pa_move_ocand", "te_pa_move_ocand_ask"):
            self.assertIn(var, one_line(MOVES_EFFECTS, "te_pa_move_cand_clear"))

    def test_a_petition_waits_its_turn_and_lands_on_no_frozen_organization(self):
        may = one_line(PT_TRIGGERS, "te_pa_org_pt_may")
        for line in ("te_pa_org_frozen = no", "te_pa_org_pt_v_again <= te_history_month_index",
                     "te_pa_org_talks_running = no", "owner = { te_pa_move_slot_open = yes }"):
            self.assertIn(line, may)
        for ask in ("demand", "recog", "terms"):
            self.assertIn("te_pa_org_pt_may = yes", one_line(PT_TRIGGERS, f"te_pa_orgv_can_{ask}"))
        self.assertIn("te_pa_org_frozen = no", one_line(PT_EFFECTS, "te_pa_org_pt_monthly"))
        self.assertIn("owner = { te_pa_pt_law_gap_over = yes }", one_line(PT_TRIGGERS, "te_pa_orgv_can_demand"))
        self.assertIn("te_pa_osa_terms_waited = yes", one_line(PT_TRIGGERS, "te_pa_orgv_can_terms"))

    def test_the_event_clears_the_move_first(self):
        close = block(PT_EFFECTS, "te_pa_org_pt_close")
        self.assertLess(close.index("te_pa_move_clear = yes"), close.index("trigger_event"))
        now = block(PT_EFFECTS, "te_pa_org_pt_answer_now")
        self.assertLess(now.index("te_pa_move_clear = yes"), now.index("te_pa_org_pt_$SHAPE$ = yes"))

    def test_a_wait_of_five_years(self):
        self.assertEqual(fig("te_pa_org_pt_wait_months"), 60)
        for shape in ("stand", "refuse"):
            self.assertIn("te_pa_org_pt_again", one_line(PT_EFFECTS, f"te_pa_org_pt_{shape}"))


# ---------------------------------------------------------------------------
# An AI government's answer (§ 21.5)
# ---------------------------------------------------------------------------


def lean_model(ask, stance=0, ig_gov=False, stage=1, hostile=0, terms_value=50):
    if ask == 1:
        out = stance * 0.25
    elif ask == 2:
        out = 1 if (ig_gov or (stage == 2 and hostile <= 0)) else -1
    else:
        out = (terms_value - 50) / 25
    return clamp(out, -1.5, 1.5)


class AiAnswerTest(unittest.TestCase):
    def lean(self, ask, stance=0, ig_gov=False, stage=1, hostile=0, terms_value=50):
        env = {"var:te_pa_org_pt_ask": ask, "te_pa_gen_od_gov_stance": stance, "te_pa_v_stage": stage,
               "te_pa_org_pt_demand_hostile_n": hostile, "te_pa_org_terms_value": terms_value,
               "te_pa_org_terms_line": 50}
        if ig_gov:
            env["var:te_pa_ig_gov"] = 1
        return val("te_pa_org_pt_ai_lean", env)

    def test_the_lean_for_each_ask(self):
        for stance in range(-8, 9):
            self.assertAlmostEqual(self.lean(1, stance=stance), lean_model(1, stance=stance))
        for ig_gov, stage, hostile in itertools.product((False, True), (1, 2), (0, 1, 2)):
            self.assertEqual(self.lean(2, ig_gov=ig_gov, stage=stage, hostile=hostile),
                             lean_model(2, ig_gov=ig_gov, stage=stage, hostile=hostile))
        for tv in range(-20, 131, 5):
            self.assertAlmostEqual(self.lean(3, terms_value=tv), lean_model(3, terms_value=tv))

    def test_it_never_pledges_a_law_its_government_does_not_want(self):
        # the AI's answer grants a petition that pledges a law only where it can be given and it would keep the pledge
        # (A2b's review, the coordinator's decision): a Demand's law, and a Terms petition's Demand where the
        # settlement would pledge it, each by one test, a governing group above neutral on the law and none below
        body = one_line(PT_EFFECTS, "te_pa_org_pt_ai_answer")
        self.assertIn("te_pa_org_pt_grantable = yes", body)
        self.assertIn("te_pa_org_pt_ai_keeps = yes", body)
        keeps = one_line(PT_TRIGGERS, "te_pa_org_pt_ai_keeps")
        self.assertIn("limit = { var:te_pa_org_pt_ask ?= 1 } te_pa_gen_od_gov_keeps = { VAR = te_pa_org_pt_law }", keeps)
        self.assertIn("limit = { var:te_pa_org_pt_ask ?= 3 te_pa_org_talks_ask_demand > 0 } "
                      "te_pa_gen_od_gov_keeps = { VAR = te_pa_org_demand }", keeps)
        # the settlement's else branch pledges the Demand on the same reading the AI tests
        self.assertIn("limit = { te_pa_org_talks_ask_demand > 0 } set_local_variable = { name = te_pa_org_tk_1 value = 1 }",
                      one_line(PT_EFFECTS, "te_pa_org_tk_set"))
        # the generated test: for each law, a governing group above neutral and none below (the summed stance above 0
        # with none opposed)
        gen = text("common/scripted_triggers/te_pa_gen_triggers.txt")
        for n, law in enumerate(SHIPPED_DEMAND_LAWS, 1):
            self.assertIn(f"AND = {{ var:$VAR$ ?= {n} owner = {{ any_interest_group = {{ is_in_government = yes "
                          f"law_stance = {{ law = law_type:{law} value > neutral }} }} NOT = {{ any_interest_group = {{ "
                          f"is_in_government = yes law_stance = {{ law = law_type:{law} value < neutral }} }} }} }} }}",
                          gen)
        # withheld, it stands aside with its reason (17)
        self.assertIn("name = te_pa_org_pt_why value = 17", body)

    def test_the_governing_groups_stance_reads_each_band_in_an_iterators_limit(self):
        # #2298: the stance is read in the iterators' own limits, never by an if inside an every_* (the load-time check
        # types that if against the country outside the iterator and logs a line a band); each governing group adds
        # +2 strongly approve to -2 strongly disapprove, as the if chain it replaced
        gen = one_line("common/script_values/te_pa_gen_values.txt", "te_pa_gen_od_gov_stance")
        for m in re.finditer(r"every_interest_group = \{", gen):
            depth, i = 0, m.end() - 1
            while True:
                depth += {"{": 1, "}": -1}.get(gen[i], 0)
                if depth == 0:
                    break
                i += 1
            self.assertNotRegex(gen[m.end():i], r"\b(if|else_if) = \{")
        levels = {"strongly_disapprove": -2, "disapprove": -1, "neutral": 0, "approve": 1, "strongly_approve": 2}
        ops = {">": lambda a, b: a > b, ">=": lambda a, b: a >= b, "<": lambda a, b: a < b,
               "<=": lambda a, b: a <= b, "=": lambda a, b: a == b}
        laws = re.split(r"\bif = \{ limit = \{ var:te_pa_org_pt_law \?= (\d+) \} ", gen)[1:]
        self.assertEqual([int(n) for n in laws[0::2]], list(range(1, len(cfg.ORG_DEMAND_LAWS) + 1)))
        for n, body in zip(laws[0::2], laws[1::2]):
            law = cfg.ORG_DEMAND_LAWS[int(n) - 1]
            bands = re.findall(r"every_interest_group = \{ limit = \{ ((?:[^{}]|\{[^{}]*\})*) \} add = (-?\d+) \}", body)
            self.assertEqual(len(bands), 4, n)
            for stance, want in levels.items():
                got = 0
                for limit, add in bands:
                    self.assertTrue(limit.startswith("is_in_government = yes "), limit)
                    tests = re.findall(r"law_stance = \{ law = law_type:([\w-]+) value (\S+) (\w+) \}", limit)
                    self.assertTrue(tests and all(t[0] == law for t in tests), limit)
                    if all(ops[op](levels[stance], levels[than]) for _l, op, than in tests):
                        got += int(add)
                with self.subTest(law=law, stance=stance):
                    self.assertEqual(got, want)

    def test_the_gov_stance_self_check_can_fail(self):
        # #2298: once a game, at an AI government's answer to a Demand, judged only where the trigger form says the sum
        # must be 1 or more
        self.assertTrue(one_line(PT_EFFECTS, "te_pa_org_pt_ai_answer").startswith(" te_pa_org_selfcheck_gov_stance = yes"))
        check = one_line(PT_EFFECTS, "te_pa_org_selfcheck_gov_stance")
        self.assertIn("var:te_pa_org_pt_ask ?= 1 te_pa_gen_od_gov_keeps = { VAR = te_pa_org_pt_law }", check)
        self.assertIn("value = te_pa_gen_od_gov_stance", check)
        self.assertIn("limit = { global_var:te_pa_sc_org_gs_sum > 0 } debug_log = \"TE_SELF_CHECK OK org_gov_stance", check)
        self.assertIn("TE_SELF_CHECK BROKEN org_gov_stance", check)
        self.assertIn("org_gov_stance", text("docs/testing/private-actors-playtest.md"))

    def test_the_reasons(self):
        for ask, code in ((1, 5), (2, 300), (3, 301)):
            self.assertEqual(val("te_pa_org_pt_ai_why_code", {"var:te_pa_org_pt_ask": ask}), code)
        cl = text("common/customizable_localization/te_pa_org_pt_custom_loc.txt")
        for code in (1, 5, 17, 300, 301):
            self.assertIn(f"var:te_pa_l_why ?= {code} }}\n\t\tlocalization_key = te_pa_why_{code}", cl)

    def test_the_answers_lines_read_their_own_reason(self):
        # #2296: the answers' container once shared its name with the stage lines' (te_pa_custom_loc.txt), and the
        # engine kept that one, so an answer's reason read in the stage ladder's words. Each name is declared once,
        # and the answers' lines (397-399) read theirs, the stage lines (360-365) the stage's.
        folder = ROOT / "common" / "customizable_localization"
        decls = {name: [] for name in ("te_pa_org_pt_why_c", "te_pa_org_why_c")}
        for path in sorted(folder.glob("*.txt")):
            for name in decls:
                decls[name] += [path.name] * len(re.findall(rf"(?m)^{name} = \{{", path.read_text("utf-8-sig")))
        self.assertEqual(decls, {"te_pa_org_pt_why_c": ["te_pa_org_pt_custom_loc.txt"],
                                 "te_pa_org_why_c": ["te_pa_custom_loc.txt"]})
        loc = text(LOC_MISC)
        for n, name in [(n, "te_pa_org_pt_why_c") for n in (397, 398, 399)] + \
                       [(n, "te_pa_org_why_c") for n in range(360, 366)]:
            with self.subTest(verb=n):
                line = re.search(rf"(?m)^ te_pa_ledger_verb_{n}:0 \"(.*)\"$", loc).group(1)
                self.assertEqual(re.findall(r"GetCustom\('(te_pa_org(?:_pt)?_why_c)'\)", line), [name])


# ---------------------------------------------------------------------------
# The pledge (§ 10.4, § 10.7)
# ---------------------------------------------------------------------------


class PledgeTest(unittest.TestCase):
    def test_the_figures(self):
        self.assertEqual((fig("te_pa_org_pl_months"), fig("te_pa_org_pl_kept_fv"), fig("te_pa_org_pl_broke_fv"),
                          fig("te_pa_org_pl_broke_griev"), fig("te_pa_org_pl_kept_recent")), (24, 30, 30, 1, 3))

    def test_kept_counts_as_not_shut_out_for_three_months(self):
        self.assertIn("te_pa_org_pl_kept_lately = yes", one_line("common/scripted_triggers/te_pa_org_triggers.txt",
                                                                 "te_pa_org_not_shut"))
        for month, kept in ((1000, True), (998, True), (997, False), (None, False)):
            env = {"te_history_month_index": 1000}
            if month is not None:
                env["var:te_pa_org_pl_kept_month"] = month
            got = val("te_pa_org_pl_v_kept", env) > val("te_pa_org_pl_kept_since", env)
            self.assertEqual(got, kept, month)

    def test_nothing_enacts_the_law(self):
        for rel in (PT_EFFECTS, OSA_EFFECTS, ORGV_EFFECTS):
            code = "\n".join(ln.split("#", 1)[0] for ln in text(rel).splitlines())
            self.assertNotIn("activate_law", code, rel)
            self.assertNotIn("start_enactment", code, rel)

    def test_a_frozen_organizations_deadline_waits(self):
        month = one_line(OSA_EFFECTS, "te_pa_osa_month")
        self.assertIn("te_pa_org_pl_until", month)


# ---------------------------------------------------------------------------
# The talks (§ 10.8)
# ---------------------------------------------------------------------------


def asks_model(banned=False, demand_open=False, recognizes=False, convict_value=0.0, restrained=False):
    """The asks it states, (code, size), largest first, at most three; the order fixed on a tie (lift, demand,
    recognition, amnesty, posture)."""
    sizes = [(4, 20 if banned else 0), (1, 15 if demand_open else 0), (2, 15 if recognizes else 0),
             (5, max(0.0, -convict_value)), (6, 5 if restrained else 0)]
    stated = [(c, s) for c, s in sizes if s > 0]
    stated.sort(key=lambda cs: -cs[1])
    return stated[:3]


class TalksTest(unittest.TestCase):
    def test_each_asks_size(self):
        base = {"te_pa_ml_repress_banned": 20, "te_pa_org_terms_demand": 15, "te_pa_ml_recog_pts": 15,
                "te_pa_ml_repress_restrained": 5}
        self.assertEqual(val("te_pa_org_talks_ask_lift", dict(base, **{"var:te_pa_org_banned": 1})), 20)
        self.assertEqual(val("te_pa_org_talks_ask_lift", base), 0)
        self.assertEqual(val("te_pa_org_talks_ask_recog", dict(base, te_pa_osa_terms_recognizes=True)), 15)
        self.assertEqual(val("te_pa_org_talks_ask_recog", dict(base, te_pa_osa_terms_recognizes=False)), 0)
        for conv in (0, -5, -15):
            self.assertEqual(val("te_pa_org_talks_ask_amnesty", dict(base, te_pa_ml_convict_value=conv)), -conv)
        self.assertEqual(val("te_pa_org_talks_ask_posture", dict(base, **{"var:te_pa_posture": -1})), 5)
        self.assertEqual(val("te_pa_org_talks_ask_posture", dict(base, **{"var:te_pa_posture": 0})), 0)

    def test_the_counter_and_the_answer(self):
        self.assertEqual((fig("te_pa_org_talks_counter_fv"), fig("te_pa_org_talks_drop_cost"),
                          fig("te_pa_org_talks_pen_step")), (10, 10, 15))
        for d1, d2, pen, tv in itertools.product((False, True), (False, True), (None, 15, 30), (40, 60, 80)):
            env = {"te_pa_org_terms_value": tv}
            if d1:
                env["var:te_pa_org_talks_d1"] = 1
            if d2:
                env["var:te_pa_org_talks_d2"] = 2
            if pen:
                env["var:te_pa_org_talks_pen"] = pen
            want = tv - 10 * d1 - 10 * d2 - (pen or 0)
            self.assertEqual(val("te_pa_org_talks_answer_value", env), want)

    def test_the_rounds(self):
        tick = one_line(PT_EFFECTS, "te_pa_org_talks_tick")
        self.assertIn("te_pa_org_talks_answer_value >= te_pa_org_terms_line", tick)
        self.assertIn("te_pa_org_talks_round >= 3", tick.replace("var:", ""))
        # a counter never drops the last ask, and at most two are dropped
        counterable = one_line(PT_TRIGGERS, "te_pa_org_talks_counterable")
        self.assertIn("has_variable = te_pa_org_talks_a2", counterable)
        self.assertIn("NOT = { has_variable = te_pa_org_talks_d2 }", one_line(PT_TRIGGERS, "te_pa_org_talks_droppable"))

    def test_the_ai_chooses_in_this_order(self):
        branches = [(k, [kk for kk, _o, _x in items(v) if kk != "limit"]) for k, _o, v in
                     items(parse(PT_EFFECTS)["te_pa_org_talks_ai"][1])]
        self.assertEqual(branches, [("if", ["te_pa_org_talks_break_off"]), ("else_if", ["te_pa_org_talks_accept"]),
                                    ("else_if", ["te_pa_org_talks_counter"]), ("else", ["te_pa_org_talks_break_off"])])
        ai = one_line(PT_EFFECTS, "te_pa_org_talks_ai")
        self.assertLess(ai.index("te_pa_org_talks_foe_governs = yes"), ai.index("te_pa_org_talks_ai_accepts = yes"))
        # it accepts whole where its Demand is not asked, or it would keep the pledge (A2b's review: the petition's test,
        # te_pa_gen_od_gov_keeps); otherwise it counters without the Demand
        accepts = one_line(PT_TRIGGERS, "te_pa_org_talks_ai_accepts")
        self.assertIn("NOT = { te_pa_org_talks_keeps = { A = 1 } }", accepts)
        self.assertIn("te_pa_gen_od_gov_keeps = { VAR = te_pa_org_demand }", accepts)
        self.assertIn("te_pa_org_talks_counter = { A = 1 }", ai)

    def test_break_off_costs(self):
        self.assertEqual((fig("te_pa_org_talks_break_griev"), fig("te_pa_org_talks_break_outrage")), (1, 5))
        brk = one_line(PT_EFFECTS, "te_pa_org_talks_break_off")
        self.assertIn("te_pa_org_terms_break = { VERB = 396 NOTE = no }", brk)

    def test_the_settlement_grants_what_was_kept(self):
        settle = one_line(OSA_EFFECTS, "te_pa_org_terms_settle")
        for piece in ("te_pa_org_pl_take = { LAW = te_pa_org_demand }", "te_pa_org_talks_close = yes"):
            self.assertIn(piece, settle)


# ---------------------------------------------------------------------------
# Call Off the Strike (§ 10.2)
# ---------------------------------------------------------------------------


class CallOffTest(unittest.TestCase):
    def test_the_price(self):
        for mil in range(0, 101, 10):
            for griev in range(0, 11, 2):
                env = {"te_pa_v_mil": mil, "te_pa_v_griev": griev}
                self.assertEqual(val("te_pa_ofv_price_calloff", env), osa.price_model(15, mil, griev), (mil, griev))

    def test_once_a_year_and_six_months_without_a_strike(self):
        self.assertIn("te_pa_ofv_calloff_waited = yes", one_line(PT_TRIGGERS, "te_pa_ofv_can_calloff"))
        self.assertIn("te_pa_ofv_v_calloff <= te_pa_osa_since_12", one_line(PT_TRIGGERS, "te_pa_ofv_calloff_waited"))
        self.assertEqual(fig("te_pa_ofv_calloff_bar_months"), 6)
        self.assertIn("te_pa_ofv_v_calloff <= te_pa_ofv_calloff_bar_since",
                      one_line(ORGV_TRIGGERS, "te_pa_orgv_can_strike"))

    def test_it_ends_the_strike_and_eases_the_entry(self):
        body = one_line(PT_EFFECTS, "te_pa_ofv_calloff")
        self.assertEqual(body.count("te_pa_strike_ease = yes"), 2)
        self.assertIn("te_pa_row_sync = yes", body)


# ---------------------------------------------------------------------------
# The Union's armed verbs (§ 10.3, § 10.7)
# ---------------------------------------------------------------------------


def reach(arm):
    return clamp(arm / 50, 0.2, 1.5)


def assn_model(ha, police, arm):
    out = max(0.0, 50 - 5 * ha - 15 * police) * reach(arm)
    return float(math.floor(min(95.0, out) + 0.5))


class ArmedVerbTest(unittest.TestCase):
    def test_sabotage_cut(self):
        for arm in (0, 10, 25, 50, 75, 100):
            env = {"te_pa_v_arm": arm}
            self.assertAlmostEqual(val("te_pa_orgv_sabot_cut_value", env), 15 * reach(arm))
        self.assertEqual(fig("te_pa_orgv_sabot_floor"), 1)

    def test_assassinate_chance(self):
        for ha, police, arm in itertools.product(range(0, 6), (False, True), (0, 25, 50, 75, 100)):
            env = {"te_pa_v_arm": arm, "te_pa_org_home_affairs_level": ha, "te_pa_orgv_secret_police": police}
            self.assertEqual(val("te_pa_orgv_assn_chance", env), assn_model(ha, police, arm), (ha, police, arm))

    def test_how_often(self):
        # once in five years, and a 10% roll at a turn (a yearly turn): at most one attempt in five years
        self.assertEqual((fig("te_pa_orgv_assn_years_months"), fig("te_pa_orgv_assn_roll")), (60, 10))
        self.assertIn("te_pa_orgv_v_assn <= te_pa_orgv_assn_since", one_line(ORGV_TRIGGERS, "te_pa_orgv_can_assassinate"))

    def test_at_armed_alone(self):
        # B1: the Union's Assassinate, and Sabotage the Union's and the Vanguard flavor's (test_pa_orgv.KIT by kind)
        self.assertEqual(one_line(ORGV_TRIGGERS, "te_pa_orgv_kit_assassinate").strip(" {}"),
                         "te_pa_gen_org_arch = 1 te_pa_v_stage = 4")
        self.assertTrue(one_line(ORGV_TRIGGERS, "te_pa_orgv_kit_sabotage").strip(" {}").startswith("te_pa_v_stage = 4"))
        for verb in ("sabotage", "assassinate"):
            # A2b's review: and never while an amnesty's pledge runs (§ 21.17: no Armed verb under the pledge)
            self.assertIn("te_pa_osa_pledge_running = no", one_line(ORGV_TRIGGERS, f"te_pa_orgv_can_{verb}"))

    def test_the_executive_is_mortal_and_let_go_first(self):
        target = one_line(ORGV_TRIGGERS, "te_pa_orgv_tgt_assn")
        self.assertIn("is_immortal = no", target)
        # A2b's review: never a head of state or an heir (§ 10.10 gives them to its carriers alone, not the Union)
        self.assertIn("is_ruler_of_any_country = no", target)
        self.assertIn("is_heir_of_own_country = no", target)
        kill = block(ORGV_EFFECTS, "te_pa_orgv_assn_kill")
        self.assertLess(kill.index("te_pa_exec"), kill.index("kill_character"))

    def test_the_self_check_can_fail(self):
        read = block(ORGV_EFFECTS, "te_pa_orgv_selfcheck_assn_read")
        self.assertIn("TE_SELF_CHECK OK org_assassin_exec", read)
        self.assertIn("TE_SELF_CHECK BROKEN org_assassin_exec", read)
        self.assertIn("te_pa_orgv_victim", read)


# ---------------------------------------------------------------------------
# The ledger and the text
# ---------------------------------------------------------------------------

CODES = (386, 390, 391, 392, 393, 394, 395, 396, 397, 398, 399, 405, 406, 407, 408, 409, 410, 411, 412, 413, 414, 415)


class LedgerTest(unittest.TestCase):
    def test_each_code_has_its_line(self):
        cl = text("common/customizable_localization/te_pa_custom_loc.txt")
        loc = text(LOC_MISC)
        for n in CODES:
            with self.subTest(code=n):
                self.assertIn(f"var:te_pa_l_verb ?= {n} }}\n\t\tlocalization_key = te_pa_ledger_verb_{n}", cl)
                self.assertRegex(loc, rf"(?m)^ te_pa_ledger_verb_{n}:0 \"")

    def test_a_secret_lines_text_names_no_author_and_no_unknown_notice_names_one(self):
        notes = text(LOC_NOTES)
        for key in ("te_pa_org_sabotage_unknown", "te_pa_org_assn_unknown"):
            for part in ("name", "desc"):
                line = re.search(rf"(?m)^ notification_{key}_{part}:0 \"(.*)\"$", notes).group(1)
                self.assertNotIn("te_pa_note_mv", line, key)

    def test_the_events_keys(self):
        ev = text(EVENTS)
        loc = text(LOC_EVENTS)
        for key in sorted(set(re.findall(r"\b(te_pa_org\.(?:5|10|11)\.\w+)", ev))):
            with self.subTest(key=key):
                self.assertRegex(loc, rf"(?m)^ {re.escape(key)}:0 \"")



# ---------------------------------------------------------------------------
# Its secret campaign money (§ 21.7)
# ---------------------------------------------------------------------------

POLITICS_EFFECTS = "common/scripted_effects/te_pa_politics_effects.txt"
POLITICS_VALUES = "common/script_values/te_pa_politics_values.txt"


class SecretMoneyTest(unittest.TestCase):
    def test_the_firms_rule_is_untouched_and_an_organization_reads_its_own(self):
        firms = one_line(POLITICS_VALUES, "te_pa_cm_hidden_value")
        self.assertIn("limit = { te_pa_is_ma = no }", firms)
        self.assertNotIn("else", firms.split("te_pa_v_bold >= te_pa_cm_secret_bold")[0])
        spend = one_line(POLITICS_EFFECTS, "te_pa_campaign_spend")
        a = spend.index("set_variable = { name = te_pa_cm_hidden value = te_pa_cm_hidden_value }")
        b = spend.index("if = { limit = { te_pa_is_ma = yes } set_variable = { name = te_pa_cm_hidden value = "
                        "te_pa_org_cm_hidden_value } }")
        self.assertLess(a, b)
        self.assertLess(b, spend.index("te_pa_spend_funds"))

    def test_only_past_moderate(self):
        body = one_line(PT_VALUES, "te_pa_org_cm_hidden_value").strip()
        self.assertTrue(body.startswith("value = 0 if = { limit = { te_pa_v_stage >= 2 }"), body)
        self.assertTrue(body.endswith("min = 0"), body)

    def test_at_risk_faded_and_rolled(self):
        self.assertIn("te_pa_org_cm_secret_quarter = yes", one_line(OSA_EFFECTS, "te_pa_osa_quarter"))
        turn = one_line(OSA_EFFECTS, "te_pa_org_turn")
        frozen = turn.index("limit = { te_pa_org_frozen = no }")
        self.assertGreater(turn.index("te_pa_org_cm_expose_roll = yes"), frozen)
        self.assertIn("multiply = te_pa_pat_keep", one_line(PT_VALUES, "te_pa_org_cm_secret_after_quarter"))
        self.assertIn("chance = te_pa_org_expose_value", one_line(PT_EFFECTS, "te_pa_org_cm_expose_roll"))
        expose = one_line(PT_EFFECTS, "te_pa_org_cm_expose")
        self.assertIn("te_pa_ledger_firm = { VERB = 45 }", expose)
        self.assertIn("remove_variable = te_pa_org_cm_secret", expose)
        reveal = one_line(PT_EFFECTS, "te_pa_org_cm_reveal")
        self.assertIn("var:te_pa_l_akind ?= 2", reveal)

    def test_its_secret_part_is_not_in_the_organizations_open_total(self):
        self.assertIn("te_pa_cm_part_open_units_value", one_line(POLITICS_EFFECTS, "te_pa_pom_add_one"))
        refresh = one_line(POLITICS_EFFECTS, "te_pa_pol_refresh")
        self.assertIn("var:te_pa_org_cm_secret", refresh)


# ---------------------------------------------------------------------------
# The shared requests (§ 10.2)
# ---------------------------------------------------------------------------


class SharedRequestTest(unittest.TestCase):
    BASES = {"down": 10, "back": 15, "gov": 15}

    def test_the_prices(self):
        for req, base in self.BASES.items():
            for mil in range(0, 101, 20):
                for griev in (0, 3, 10):
                    env = {"te_pa_v_mil": mil, "te_pa_v_griev": griev}
                    self.assertEqual(val(f"te_pa_ofv_price_{req}", env), osa.price_model(base, mil, griev),
                                     (req, mil, griev))

    def test_the_gates(self):
        for req in self.BASES:
            gate = one_line(PT_TRIGGERS, f"te_pa_ofv_can_{req}")
            with self.subTest(req=req):
                self.assertIn("te_pa_osa_live = yes", gate)
                self.assertIn("te_pa_osa_open_stage = yes", gate)
                self.assertIn(f"te_pa_ofv_affordable = {{ REQ = {req} }}", gate)
        self.assertIn("te_pa_ofv_stood_down = no", one_line(PT_TRIGGERS, "te_pa_ofv_can_down"))
        self.assertIn("te_pa_ofv_backs_law = no", one_line(PT_TRIGGERS, "te_pa_ofv_can_back"))
        gov = one_line(PT_TRIGGERS, "te_pa_ofv_can_gov")
        self.assertIn("te_pa_ofv_gov_waited = yes", gov)
        self.assertIn("te_pa_ofv_money_goes = yes", gov)
        self.assertIn("te_pa_ofv_v_gov <= te_pa_osa_since_12", one_line(PT_TRIGGERS, "te_pa_ofv_gov_waited"))

    def test_its_campaign_waits_while_it_stands_down(self):
        self.assertIn("te_pa_ofv_stood_down = no", one_line(ORGV_TRIGGERS, "te_pa_orgv_can_campaign"))
        self.assertIn("set_variable = { name = te_pa_org_down_law value = te_pa_fv_enacting_n }",
                      one_line(PT_EFFECTS, "te_pa_ofv_down"))
        back = one_line(PT_EFFECTS, "te_pa_ofv_back")
        self.assertIn("set_variable = { name = te_pa_org_down_law value = te_pa_fv_enacting_n }", back)
        self.assertIn("set_variable = { name = te_pa_org_back_law value = te_pa_fv_enacting_n }", back)
        # the marks go at the settlement and at its quarter
        self.assertIn("te_pa_ofv_settled = yes", one_line("common/scripted_effects/te_pa_favor_effects.txt",
                                                         "te_pa_fv_law_settled"))
        self.assertIn("te_pa_ofv_quarter = yes", one_line(OSA_EFFECTS, "te_pa_osa_quarter"))

    def test_the_spends_and_the_firms_pick(self):
        spend = one_line(PT_EFFECTS, "te_pa_ofv_back_spend")
        self.assertIn("te_pa_campaign_spend = { SIZE = full }", spend)
        self.assertIn("set_variable = { name = te_pa_cm_lawside value = 1 }", spend)
        for var in ("te_pa_stake_law", "te_pa_stake_trade", "te_pa_stake_sign", "te_pa_cm_lawside"):
            self.assertIn(f"remove_variable = {var}", spend)
        gov = one_line(PT_EFFECTS, "te_pa_ofv_gov")
        self.assertIn("set_variable = { name = te_pa_cm_gov value = 1 } te_pa_campaign_spend = { SIZE = full } "
                      "remove_variable = te_pa_cm_gov", gov)
        # the firms' pick: the firm's block first, as it was; the organization's two branches after it
        pick = one_line(POLITICS_EFFECTS, "te_pa_cm_pick")
        firm = "if = { limit = { te_pa_is_ma = no } if = { limit = { var:te_pa_cm_gov ?= 1 } te_pa_cm_pick_gov = yes "\
               "set_variable = { name = te_pa_cm_why value = 8 } } }"
        self.assertIn(firm + " else_if = { limit = { var:te_pa_cm_gov ?= 1 }", pick)
        self.assertIn("else_if = { limit = { var:te_pa_cm_lawside ?= 1 } te_pa_ofv_pick_law = yes", pick)

    def test_never_an_ai_governments(self):
        for req in self.BASES:
            sgui = one_line("common/scripted_guis/te_pa_osa_sguis.txt", f"te_pa_ofv_{req}_sgui")
            self.assertIn("ai_is_valid = { always = no }", sgui)
            self.assertNotIn(f"te_pa_ofv_{req} = yes", one_line(OSA_EFFECTS, "te_pa_org_ai_open"))


# ---------------------------------------------------------------------------
# Its name in a notice (the owner, 2026-12-02)
# ---------------------------------------------------------------------------


class NoticeNameTest(unittest.TestCase):
    KEYS = (("notification_te_pa_org_pt_declared_desc", LOC_NOTES), ("notification_te_pa_org_pl_broken_desc", LOC_NOTES),
            ("notification_te_pa_org_sabotage_known_desc", LOC_NOTES),
            ("notification_te_pa_org_assn_known_desc", LOC_NOTES),
            ("notification_te_pa_org_assn_failed_desc", LOC_NOTES), ("alert_te_pa_org_pt_due_desc", LOC_NOTES),
            ("alert_te_pa_org_pt_pending_desc", LOC_NOTES), ("te_pa_org.5.d_demand", LOC_EVENTS),
            ("te_pa_org.5.d_demand_mil", LOC_EVENTS), ("te_pa_org.5.d_recog", LOC_EVENTS),
            ("te_pa_org.5.d_terms", LOC_EVENTS), ("te_pa_org.10.d", LOC_EVENTS), ("te_pa_org.11.d", LOC_EVENTS))

    def test_the_organization_by_its_own_name(self):
        for key, rel in self.KEYS:
            line = re.search(rf"(?m)^ {re.escape(key)}:0 \"(.*)\"$", text(rel)).group(1)
            with self.subTest(key=key):
                self.assertNotIn("organization of the", line)
                self.assertRegex(line, r"GetCustom\('te_pa_org_(?:pt_)?name_cn'\)")

    def test_the_name_is_staged_before_each_notice(self):
        self.assertIn("set_variable = { name = te_pa_org_name_stage value = scope:$MV$.var:te_pa_org_name }",
                      one_line(PT_EFFECTS, "te_pa_org_ev_stage"))
        notice = one_line(ORGV_EFFECTS, "te_pa_orgv_arm_notice")
        self.assertLess(notice.index("te_pa_org_ev_stage = { MV = te_pa_note_mv }"), notice.index("post_notification"))



class PlaytestTest(unittest.TestCase):
    def test_the_slices_in_game_checks_are_listed(self):
        source = text("docs/testing/private-actors-playtest.md")
        self.assertIn("(items 506 to 520; 2026-12-02)", source)
        for item, words in ((506, "pa7a2b_open"), (507, "pa7a2b_due"), (510, "pa7a2b_talks"), (512, "pa7a2b_armed"),
                            (513, "pa7a2b_assn"), (516, "Secret campaign money"), (517, "Stand Down"),
                            (518, "Back the Groups"), (519, "capacity"), (520, "item 468")):
            with self.subTest(item=item):
                entry = re.search(rf"(?ms)^{item}\. (.*?)(?=^\d+\. |^#|\Z)", source)
                self.assertIsNotNone(entry)
                self.assertIn(words, entry.group(1))
        self.assertIn("org_assassin_exec", source)


# ---------------------------------------------------------------------------
# The break-it review's fixes (A2b's review, 2026-12-02)
# ---------------------------------------------------------------------------


class ReviewTest(unittest.TestCase):
    def test_the_rule_off_clears_an_organizations_petition(self):
        # te_pa_actions_teardown clears the slot only where a firm holds it (te_pa_move_firm); an organization's petition
        # (te_pa_move_org) ran on at the rule's return with its ask gone, and an AI government's answer paid a
        # refusal's or a stand-aside's costs for nothing
        actions = one_line("common/scripted_effects/te_pa_actions_effects.txt", "te_pa_actions_teardown")
        self.assertIn("if = { limit = { has_variable = te_pa_move_firm } te_pa_move_clear = yes }", actions)
        teardown = one_line(OSA_EFFECTS, "te_pa_osa_teardown")
        self.assertIn("if = { limit = { has_variable = te_pa_move_org } te_pa_move_clear = yes }", teardown)
        self.assertIn("te_pa_drop = { VAR = te_pa_move_org }", one_line(MOVES_EFFECTS, "te_pa_move_clear"))

    def test_the_month_end_refresh_runs_only_where_there_is_an_organization_or_a_cost(self):
        # te_pa_gen_ma_any_hosted is always true on main since A2b: as the guard, it ran the refresh in every country
        guard = one_line(OSA_EFFECTS, "te_pa_osa_month_end")
        self.assertNotIn("te_pa_gen_ma_any_hosted", guard)
        self.assertTrue(guard.strip().startswith("if = { limit = { OR = { te_pa_osa_any_org = yes "), guard)
        refresh = block(OSA_EFFECTS, "te_pa_osa_refresh")
        # every country variable or modifier the refresh clears where nothing holds it keeps the guard open
        for var in sorted(set(re.findall(r"te_pa_drop = \{ VAR = (te_pa_c_\w+) \}", refresh))
                          | set(re.findall(r"remove_variable = (te_pa_c_\w+)", refresh))):
            if var == "te_pa_c_em_none_since":  # only while Emergency Measures stand (te_pa_c_emergency)
                continue
            with self.subTest(var=var):
                self.assertIn(f"has_variable = {var}", guard)

    def test_a_petitions_month_reads_its_organization_behind_its_guard(self):
        # no multi-child NOT (scripting best practices: it reads every child, so its exists guarded nothing)
        month = one_line(PT_EFFECTS, "te_pa_org_pt_monthly")
        self.assertNotIn("NOT = { exists", month)
        self.assertTrue(month.strip().startswith("if = { limit = { exists = var:te_pa_move_org var:te_pa_move_org = {"),
                        month)
        suspend = one_line(PT_EFFECTS, "te_pa_org_pt_suspend")
        for var in ("te_pa_move_org", "te_pa_move_ocand"):
            self.assertIn(f"exists = var:{var} var:{var} ?= scope:te_pa_org_gone_mv", suspend)

    def test_a_sabotage_ends_with_its_states_owner(self):
        mark = one_line(ORGV_EFFECTS, "te_pa_orgv_sabot_mark")
        self.assertIn("set_variable = { name = te_pa_st_sabot_by value = scope:te_pa_home }", mark)
        state = one_line(ORGV_EFFECTS, "te_pa_orgv_sabot_state_monthly")
        self.assertIn("remove_modifier_if_exists_effect = { MODIFIER = te_pa_org_sabotaged }", state)
        self.assertIn("owner = var:te_pa_st_sabot_by", state)
        pulse = one_line("common/scripted_effects/te_pa_trust_effects.txt", "te_pa_state_monthly")
        self.assertIn("if = { limit = { has_variable = te_pa_st_sabot_by te_pa_on = yes } "
                      "te_pa_orgv_sabot_state_monthly = yes }", pulse)

    def test_the_talks_give_only_what_can_still_be_given(self):
        # its Demand: not a law already being enacted, as the petition's (te_pa_orgv_can_demand)
        self.assertIn("NOT = { te_pa_gen_od_enacting = { VAR = te_pa_org_demand } }",
                      one_line(PT_VALUES, "te_pa_org_talks_ask_demand"))
        self.assertIn("NOT = { te_pa_gen_od_enacting = { VAR = te_pa_org_demand } }",
                      one_line(PT_TRIGGERS, "te_pa_orgv_can_demand"))
        tk = one_line(PT_EFFECTS, "te_pa_org_tk_set")
        self.assertIn("te_pa_org_talks_keeps = { A = 1 } te_pa_org_talks_ask_demand > 0", tk)
        # recognition not given to a banned organization unless the deal lifts the ban
        self.assertIn("OR = { NOT = { has_variable = te_pa_org_banned } te_pa_org_talks_keeps = { A = 4 } }", tk)
        self.assertIn("te_pa_org_talks_keeps = { A = 4 } has_variable = te_pa_org_banned", tk)

    def test_the_amnesty_is_asked_only_for_convicted_leaders(self):
        state = one_line(PT_EFFECTS, "te_pa_org_talks_state")
        tail = state[state.index("else = { te_pa_org_talks_add = { A = 6 }"):]
        self.assertIn("if = { limit = { te_pa_org_talks_ask_amnesty > 0 } te_pa_org_talks_add = { A = 5 } }", tail)

    def test_stand_down_needs_its_movement_against_the_law(self):
        # the coordinator's decision: as the firms' (te_pa_fv_opposes), greyed with its reason otherwise
        self.assertIn("te_pa_ofv_opposes = yes", one_line(PT_TRIGGERS, "te_pa_ofv_can_down"))
        self.assertIn("te_pa_osa_row_is = { IS = te_pa_ofv_opposes TT = te_pa_ofv_opposes_tt }",
                      one_line(PT_TRIGGERS, "te_pa_ofv_down_row"))
        self.assertIn("law_enactment_stance = { law = owner.currently_enacting_law.type value < neutral }",
                      one_line(PT_TRIGGERS, "te_pa_ofv_opposes"))
        self.assertIn(" te_pa_ofv_opposes_tt:0 ", text(LOC_MISC))
        # Back This Law is for the law, so it needs no such stance
        self.assertNotIn("te_pa_ofv_opposes", one_line(PT_TRIGGERS, "te_pa_ofv_can_back"))

    def test_its_own_campaign_never_goes_in_secret(self):
        # the Union's kit table gives Campaign at Moderate alone; the branch for a Militant one is gone
        campaign = one_line(ORGV_TRIGGERS, "te_pa_orgv_can_campaign")
        self.assertNotIn("te_pa_v_stage", campaign)
        self.assertIn("owner = { te_pa_ef_public = no }", campaign)
        self.assertEqual(one_line(ORGV_TRIGGERS, "te_pa_orgv_kit_campaign").strip(" {}"), "te_pa_v_stage = 1")

    def test_money_the_government_asked_for_brings_its_scandal(self):
        # the firms' mark at each request's spend, and the firms' scandal at an exposure, first; one mechanism
        for name in ("te_pa_ofv_back_spend", "te_pa_ofv_gov"):
            self.assertIn("limit = { var:te_pa_spent ?= 1 } te_pa_fv_cm_mark = yes", one_line(PT_EFFECTS, name))
        expose = one_line(PT_EFFECTS, "te_pa_org_cm_expose").strip()
        self.assertTrue(expose.startswith("if = { limit = { has_variable = te_pa_fv_cm_asked } set_variable = { name = "
                                          "te_pa_fv_cm_asked value = te_pa_org_cm_asked_now } te_pa_fv_cm_exposed = yes }"),
                        expose[:200])
        self.assertIn("value = te_pa_fv_v_cm_asked max = te_pa_org_v_cm_secret",
                      one_line(PT_VALUES, "te_pa_org_cm_asked_now"))
        # the mark goes with the money at its quarter, and waits with the record in the mirror
        self.assertIn("te_pa_fv_cm_unmark = yes", one_line(PT_EFFECTS, "te_pa_org_cm_secret_quarter"))
        self.assertLessEqual({"te_pa_fv_cm_asked", "te_pa_fv_cm_asked_law"}, set(cfg.ORG_RECORD_A2B))
        # the scandal's notice names the organization; a firm's keeps its own
        exposed = one_line("common/scripted_effects/te_pa_favor_effects.txt", "te_pa_fv_cm_exposed")
        self.assertIn("limit = { te_pa_is_ma = yes } save_scope_as = te_pa_note_mv", exposed)
        self.assertIn("post_notification = te_pa_org_cm_scandal", exposed)
        self.assertIn("else = { save_scope_as = te_pa_note_firm", exposed)
        notes = text(LOC_NOTES)
        for key in ("name", "desc", "tooltip"):
            self.assertIn(f"notification_te_pa_org_cm_scandal_{key}:", notes)
        self.assertIn("te_pa_org_cm_scandal = {", text("common/messages/te_pa_messages.txt"))
        # the requests' hover says so before the player buys it
        hover = re.search(r'^ te_pa_ofv_cm_secret_tt:0 "(.*)"$', text(LOC_MISC), re.M).group(1)
        self.assertIn("the scandal is ours", hover)
        self.assertIn("te_pa_fv_k_scandal_limits", hover)
        self.assertIn("te_pa_fv_k_scandal_public", hover)

    def test_the_mirror_is_read_only_where_one_is_held(self):
        # a labor movement below the founding floor in a country that never had a Union reads one or two fields a
        # month, not the mirror's 340
        attach = one_line("common/scripted_effects/te_pa_ma_effects.txt", "te_pa_ma_attach")
        # (slice C: after a slot type's find of its identity slot, whose mirror the read then reads)
        self.assertTrue(attach.strip().startswith(
            "if = { limit = { te_pa_gen_ma_slot_type = yes } te_pa_gen_ma_slot_find = yes te_pa_org_slot_guard = yes } "
            "te_pa_gen_ma_type_do = { DO = te_pa_ma_mirror_read_held }"), attach[:200])
        held = one_line("common/scripted_effects/te_pa_ma_effects.txt", "te_pa_ma_mirror_read_held")
        self.assertIn("OR = { scope:te_pa_home = { has_variable = te_pa_mam_init_$MV$ } has_variable = te_pa_ma_born }",
                      held)
        self.assertIn("te_pa_gen_ma_mirror_read = { MV = $MV$ }", held)
        # every mirror write sets the marker it tests (the record's te_pa_init, present at every write)
        write = one_line("common/scripted_effects/te_pa_gen_effects.txt", "te_pa_gen_ma_mirror_write")
        self.assertIn("set_variable = { name = te_pa_mam_init_$MV$ value = scope:te_pa_mam_actor.var:te_pa_init }", write)
        # the suspend leaves te_pa_ma_born, so leftover fields are still read away
        suspend = one_line("common/scripted_effects/te_pa_ma_effects.txt", "te_pa_ma_suspend")
        self.assertNotIn("te_pa_ma_born", suspend)

    def test_assassinate_before_sabotage_in_labors_share(self):
        act = one_line(ORGV_EFFECTS, "te_pa_orgv_act")
        share = act[act.index("var:te_pa_goal ?= 306"):act.index("var:te_pa_goal ?= 304")]
        self.assertLess(share.index("V = assassinate"), share.index("V = sabotage"))
        # a failed roll spends nothing, so the turn falls to Sabotage
        self.assertIn("random = { chance = te_pa_orgv_assn_roll te_pa_orgv_assn_attempt = yes }",
                      one_line(ORGV_EFFECTS, "te_pa_orgv_do_assassinate"))

    def test_a_sweep_holds_its_hundred_authority(self):
        # the modifier carries 1 (country_authority_cost_add); the multiplier is the total, 100 a Sweep (§ 10.5), not
        # the count of Sweeps
        self.assertIn("country_authority_cost_add = 1", block("common/static_modifiers/te_pa_modifiers.txt",
                                                               "te_pa_osa_sweep_auth"))
        refresh = one_line(OSA_EFFECTS, "te_pa_osa_refresh")
        self.assertIn("set_variable = { name = te_pa_c_sweep_auth value = te_pa_osa_sweep_auth_total }", refresh)
        total = one_line("common/script_values/te_pa_osa_values.txt", "te_pa_osa_sweep_auth_total")
        self.assertIn("multiply = te_pa_osa_sweep_authority", total)
        self.assertEqual(fig("te_pa_osa_sweep_authority"), 100)


if __name__ == "__main__":
    unittest.main()
