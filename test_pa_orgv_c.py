"""Private Actors organizations, slice C: the National organization's arithmetic and its verbs' fixed forms
(docs/superpowers/specs/2026-12-01-pa-organizations-design.md § 10.3, § 10.6, § 10.7, § 11.2, § 21.4, § 21.10).

Each value is evaluated from the script (te_pa_orgv_c_values.txt and the values it reads, by test_pa_org's evaluator)
and held to a Python model written from the design's own figures, so a builder who moves a term, a bound or a branch
hears of it here. Pinned:

- Autonomy (307, § 10.6): its pressure is the turn's band reading (60, 40, 20 or 0), the National organization's alone,
  and the bands are read state by state at the 40, 60 and 80 lines of its people's acceptance; its weight is
  1 + Boldness / 2, held to 0.5 to 1.5;
- Disobedience once in two years, a Parallel Administration for two, a concession's Boycott and Sabotage each a year;
- Parallel Administration's income, half a year's dues held to the room under the Funds' cap, never below 0;
- the Sabotage of a concession: 20 times the armed wing's reach off the stronger slot;
- the concession's Trouble terms (§ 11.2, § 10.3): +10, +15 and +20, each in te_pa_cn_trouble_value, and the one
  definition that reads a walked organization's people beyond a comparison named in the identity audit's WALK_TERMS;
- each mark's writer is a ladder of literal multipliers (a year for Disobedience, two for Parallel Administration);
- the ledger's codes 436 to 443, each with its text, its probe tier and its counter.

The verb lists and the kit by stage are test_pa_orgv.py's (VERB_LISTS, KIT). Why Autonomy's list is not the design's
order (§ 21.4: Parallel Administration, Disobedience, Boycott, Attack, Sabotage): an Underground or Armed organization
reaches Parallel Administration first, so the next verb a year must be one it can use while its administration stands;
Disobedience waits two years and the Boycott and Sabotage of a concession need an outsider's concession in its states,
so a list in the design's order would give Attack every year a concession exists and Sabotage none. Assassinate of a
leader takes Power's place (the Vanguard or paramilitary's list) before the armed verbs, and each armed mark passes over
a state it already holds, so the armed verbs rotate over its states.

Run: .venv/bin/python -m pytest test_pa_orgv_c.py -q
"""

import itertools
import re
import unittest
from pathlib import Path

import pa_identity_audit
from scripts.generators import gen_ai_probe
from test_pa_org import Eval, block, items, parse

ROOT = Path(__file__).resolve().parent

C_VALUES = "common/script_values/te_pa_orgv_c_values.txt"
C_EFFECTS = "common/scripted_effects/te_pa_orgv_c_effects.txt"
C_TRIGGERS = "common/scripted_triggers/te_pa_orgv_c_triggers.txt"
ORGV_EFFECTS = "common/scripted_effects/te_pa_orgv_effects.txt"
ABROAD_VALUES = "common/script_values/te_pa_abroad_values.txt"
VALUE_FILES = (C_VALUES, "common/script_values/te_pa_goals_values.txt", "common/script_values/te_pa_orgv_values.txt")


def text(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8-sig")


def flat(rel: str, name: str) -> str:
    return re.sub(r"\s+", " ", block(rel, name)).strip()


class CEval(Eval):
    """test_pa_org's evaluator, with a local variable read as a reading (`local_var:x`, absent while unset)."""

    def __init__(self, env: dict):
        merged = {}
        for rel in VALUE_FILES:
            merged.update(parse(rel))
        super().__init__(merged, env)

    def holds(self, limit) -> bool:
        for key, op, v in items(limit):
            if key == "has_local_variable":
                ok = f"local_var:{v}" in self.env
            else:
                ok = super().holds({key: (op, v)})
            if not ok:
                return False
        return True

    def value(self, name: str) -> float:
        return self.num(name)


def clamp(x, lo, hi):
    return max(lo, min(hi, x))


# ---------------------------------------------------------------------------
# 307 Autonomy (§ 10.6, § 21.4)
# ---------------------------------------------------------------------------

BANDS = ((40, 60), (60, 40), (80, 20))  # acceptance below the line: the pressure


def bands_model(acceptances) -> float:
    """§ 10.6's bands: 60 below 40 in any of its states, 40 below 60, 20 below 80, else 0."""
    out = 0.0
    for acc in acceptances:
        for line, p in BANDS:
            if acc < line:
                out = max(out, p)
                break
    return out


def ladder(rel: str, name: str, test: str) -> list:
    """The band ladder's branches in order: (the band it guards with, the acceptance line, the band it sets)."""
    body = flat(rel, name)
    got = re.findall(r"limit = \{ local_var:te_pa_orgv_af < (\w+) " + test + r" = \{ target = scope:te_pa_orgv_mv\.\w+ "
                     r"value < (\d+) \} \} set_local_variable = \{ name = te_pa_orgv_af value = (\w+) \}", body)
    return [(guard, int(line), band) for guard, line, band in got]


def run_ladder(steps, values: dict, acceptances) -> float:
    """The ladder as the engine runs it, state by state (an if and its else_ifs, the first whose limit holds)."""
    af = 0.0
    for acc in acceptances:
        for guard, line, band in steps:
            if af < values[guard] and acc < line:
                af = values[band]
                break
    return af


class AutonomyTest(unittest.TestCase):
    def test_the_pressure_is_the_turns_reading_and_the_national_organizations_alone(self):
        for arch, af in itertools.product((1, 2, 3, 4), (None, 0, 20, 40, 60)):
            env = {"te_pa_gen_org_arch": arch}
            if af is not None:
                env["local_var:te_pa_orgv_af"] = af
            with self.subTest(arch=arch, af=af):
                self.assertEqual(CEval(env).value("te_pa_p_o_auton_value"), af if arch == 3 and af else 0)

    def test_the_weight(self):
        for bold in (-2, -1, -0.4, 0, 0.4, 1, 2):
            with self.subTest(bold=bold):
                got = CEval({"te_pa_v_bold_t": bold}).value("te_pa_w_o_auton_value")
                self.assertAlmostEqual(got, clamp(1 + 0.5 * bold, 0.5, 1.5))

    def test_the_bands_read_state_by_state(self):
        values = {k: CEval({}).value(k) for k in ("te_pa_p_o_auton_hi", "te_pa_p_o_auton_mid", "te_pa_p_o_auton_lo")}
        self.assertEqual(list(values.values()), [60, 40, 20])
        for name, test in (("te_pa_orgv_c_turn", "state_cultural_acceptance"),
                           ("te_pa_orgv_c_auton_faith", "state_religious_acceptance")):
            steps = ladder(C_EFFECTS, name, test)
            with self.subTest(ladder=name):
                self.assertEqual(steps, [("te_pa_p_o_auton_hi", 40, "te_pa_p_o_auton_hi"),
                                         ("te_pa_p_o_auton_mid", 60, "te_pa_p_o_auton_mid"),
                                         ("te_pa_p_o_auton_lo", 80, "te_pa_p_o_auton_lo")])
            for accs in itertools.product((10, 45, 59, 60, 75, 80, 95), repeat=3):
                with self.subTest(ladder=name, acceptances=accs):
                    self.assertEqual(run_ladder(steps, values, accs), bands_model(accs))

    def test_the_turn_reads_its_people_before_its_goals(self):
        read = flat(C_EFFECTS, "te_pa_orgv_c_turn")
        # 0 first, so a cause's organization (people 0) and a turn whose states pass no band read 0, and no organization
        # reads another's reading (a local lives on through the country's walk)
        self.assertTrue(read.startswith("set_local_variable = { name = te_pa_orgv_af value = 0 }"))
        # the culture's ladder (te_pa_orgv_c_auton_culture's body) runs in each homeland state
        self.assertIn("limit = { te_pa_gen_org_people = 1 } owner = { every_scope_state = { limit = { state_region = "
                      "{ is_homeland = scope:te_pa_orgv_mv.culture } } if = { limit = { local_var:te_pa_orgv_af < "
                      "te_pa_p_o_auton_hi state_cultural_acceptance = {", read)
        self.assertIn("limit = { te_pa_gen_org_people = 2 } owner = { ordered_scope_state = { limit = { is_incorporated "
                      "= yes } order_by = te_pa_orgv_st_turmoil min = 0 max = 3 check_range_bounds = no "
                      "te_pa_orgv_c_auton_faith = yes } }", read)
        turn = flat(ORGV_EFFECTS, "te_pa_orgv_turn")
        self.assertIn("if = { limit = { te_pa_gen_org_arch = 3 } te_pa_orgv_c_turn = yes }", turn)
        self.assertLess(turn.index("te_pa_orgv_c_turn = yes"), turn.index("te_pa_orgv_choose_goal = yes"))
        self.assertTrue(flat(C_EFFECTS, "te_pa_orgv_c_turn").startswith("set_local_variable = { name = te_pa_orgv_af value = 0 }"))


# ---------------------------------------------------------------------------
# The verbs' sizes and waits (§ 10.3)
# ---------------------------------------------------------------------------


class SizesTest(unittest.TestCase):
    def test_the_waits_and_the_ends(self):
        ev = CEval({"te_history_month_index": 1000})
        self.assertEqual(ev.value("te_pa_orgv_c_disobey_since"), 976)
        self.assertEqual(ev.value("te_pa_orgv_c_parallel_end"), 1024)
        self.assertEqual(ev.value("te_pa_orgv_c_cn_end"), 1012)
        self.assertIn("te_pa_orgv_c_v_disobey <= te_pa_orgv_c_disobey_since", flat(C_TRIGGERS, "te_pa_orgv_can_disobey"))

    def test_the_readers_are_far_in_the_past_while_unset(self):
        for name, var in (("te_pa_orgv_c_v_disobey", "te_pa_org_disobey_month"),
                          ("te_pa_orgv_c_v_parallel", "te_pa_org_parallel_until"),
                          ("te_pa_orgv_c_v_cboy", "te_pa_st_cboy_until"),
                          ("te_pa_orgv_c_v_csab", "te_pa_st_csab_until")):
            with self.subTest(reader=name):
                self.assertEqual(CEval({}).value(name), -1000)
                self.assertEqual(CEval({f"var:{var}": 1010}).value(name), 1010)

    def test_parallel_administrations_income_is_held_to_the_room(self):
        for year, room in ((1000, 5000), (1000, 300), (1000, 0), (0, 5000), (1000, -200)):
            with self.subTest(year=year, room=room):
                got = CEval({"te_pa_funds_year": year, "te_pa_funds_room": room}).value("te_pa_orgv_c_parallel_income")
                self.assertEqual(got, max(0, min(0.5 * year, room)))
        # it pays at its setting up and at each turn while its state is still its country's and still holds it
        pay = flat(C_EFFECTS, "te_pa_orgv_c_turn")
        self.assertIn("owner ?= scope:te_pa_home", pay)
        self.assertIn("has_variable = te_pa_st_parallel_by", pay)
        self.assertIn("te_pa_orgv_c_parallel_take = yes", flat(C_EFFECTS, "te_pa_orgv_do_parallel"))

    def test_the_sabotage_cuts_the_stronger_slot(self):
        for reach in (0.2, 1.0, 1.5):
            with self.subTest(reach=reach):
                self.assertAlmostEqual(CEval({"te_pa_org_reach_arm": reach}).value("te_pa_orgv_c_csab_cut_value"),
                                       20 * reach)
        self.assertIn("te_pa_orgv_c_cn_strike = yes", flat(C_EFFECTS, "te_pa_orgv_do_sabotage_cn"))
        body = flat(C_EFFECTS, "te_pa_orgv_c_cn_strike")
        self.assertIn("te_pa_orgv_cut value = te_pa_orgv_c_csab_cut_value", body)
        self.assertIn("limit = { te_pa_orgv_c_cn_on = { N = 1 } te_pa_orgv_c_cn_str_1 >= te_pa_orgv_c_cn_str_2 } "
                      "te_pa_orgv_c_cn_cut = { N = 1 }", body)
        self.assertIn("else_if = { limit = { te_pa_orgv_c_cn_on = { N = 2 } } te_pa_orgv_c_cn_cut = { N = 2 } }", body)
        for n in (1, 2):
            self.assertEqual(CEval({}).value(f"te_pa_orgv_c_cn_str_{n}"), -1)


# ---------------------------------------------------------------------------
# The concession's Trouble (§ 11.2, § 10.3, § 13.4)
# ---------------------------------------------------------------------------


class TroubleTest(unittest.TestCase):
    def test_the_three_terms(self):
        ev = CEval({})
        self.assertEqual([ev.value(f"te_pa_cn_t_{t}") for t in ("org", "org_boycott", "org_sabotage")], [10, 15, 20])
        trouble = flat(ABROAD_VALUES, "te_pa_cn_trouble_value")
        terms = ("if = { limit = { te_pa_org_cn_homeland_term = yes } add = te_pa_cn_t_org }",
                 "if = { limit = { te_pa_orgv_c_v_cboy > te_history_month_index } add = te_pa_cn_t_org_boycott }",
                 "if = { limit = { te_pa_orgv_c_v_csab > te_history_month_index } add = te_pa_cn_t_org_sabotage }")
        for term in terms:
            with self.subTest(term=term):
                self.assertIn(term, trouble)
                # added before the value's bounds, so they hold the sum
                self.assertLess(trouble.index(term), trouble.index(" min = "))

    def test_the_homeland_term(self):
        term = flat(C_TRIGGERS, "te_pa_org_cn_homeland_term")
        for test in ("te_pa_osa_is_org = yes", "te_pa_gen_org_arch = 3", "te_pa_gen_org_people = 1",
                     "te_pa_v_stage >= 2", "te_pa_org_frozen = no",
                     "scope:te_pa_cn_state.state_region = { is_homeland = prev.culture }"):
            with self.subTest(test=test):
                self.assertIn(test, term)
        self.assertTrue(term.startswith("scope:te_pa_cn_host = { any_political_movement = {"))

    def test_the_term_is_the_audits_one_walk_term_and_only_the_trouble_reads_it(self):
        self.assertEqual(pa_identity_audit.WALK_TERMS, ("te_pa_org_cn_homeland_term",))
        readers = [p.relative_to(ROOT).as_posix() for p in (ROOT / "common").rglob("*.txt")
                   if "te_pa_org_cn_homeland_term = yes" in p.read_text(encoding="utf-8-sig")]
        self.assertEqual(readers, [ABROAD_VALUES])


# ---------------------------------------------------------------------------
# The forms the engine needs, the ledger and the record
# ---------------------------------------------------------------------------


class FormTest(unittest.TestCase):
    def test_each_mark_is_a_ladder_of_literals(self):
        for m, days in (("disobey", 365), ("parallel", 730)):
            with self.subTest(mark=m):
                body = block(C_EFFECTS, f"te_pa_orgv_mark_{m}")
                self.assertLess(body.index(f"remove_modifier_if_exists_effect = {{ MODIFIER = te_pa_org_{m} }}"),
                                body.index("add_modifier"))
                adds = re.findall(rf"add_modifier = \{{ name = te_pa_org_{m} days = {days} multiplier = ([\d.]+) \}}",
                                  body)
                self.assertEqual(adds, ["1.5", "1.25", "1", "0.75", "0.5", "0.25"])
                lines = [float(x) for x in re.findall(r"local_var:te_pa_orgv_sm >= ([\d.]+)", body)]
                self.assertEqual(lines, [1.375, 1.125, 0.875, 0.625, 0.375])

    def test_the_modifiers(self):
        mods = parse("common/static_modifiers/te_pa_modifiers.txt")
        self.assertEqual(dict((k, v) for k, _o, v in items(mods["te_pa_org_disobey"][1]) if k != "icon"),
                         {"state_tax_collection_mult": "-0.15"})
        self.assertEqual(dict((k, v) for k, _o, v in items(mods["te_pa_org_parallel"][1]) if k != "icon"),
                         {"state_tax_collection_mult": "-0.25",
                          "state_bureaucracy_population_base_cost_factor_mult": "0.1"})

    def test_the_ledger_lines(self):
        custom = text("common/customizable_localization/te_pa_custom_loc.txt")
        loc = text("localization/english/te_miscellaneous_l_english.yml")
        # 436 to 443 the National organization's (slice C), 444 and 445 the Reform league's Boycott and tax strike
        # (slice D)
        for code in range(436, 446):
            with self.subTest(code=code):
                self.assertIn(f"te_pa_ledger_verb_{code}", custom)
                self.assertRegex(loc, rf"\n te_pa_ledger_verb_{code}:\d? \"")
                self.assertIn(code, gen_ai_probe.PA_LEDGER)
                self.assertIn(code, gen_ai_probe.PA_ORG_COUNTERS.values())
        self.assertEqual(gen_ai_probe.PA_LEDGER[443][0], "state")
        self.assertEqual({gen_ai_probe.PA_ORG_COUNTERS[c] for c in gen_ai_probe.PA_ORG_C_COUNTERS}, set(range(436, 446)))
        # the secret lines are told once the network (437, 439) or the wing (442) is exposed
        self.assertIn("437", block(ORGV_EFFECTS, "te_pa_orgv_reveal_cell"))
        self.assertIn("439", block(ORGV_EFFECTS, "te_pa_orgv_reveal_cell"))
        self.assertIn("442", block(ORGV_EFFECTS, "te_pa_orgv_reveal_arm"))
        self.assertRegex(loc, r"\n te_pa_org_goal_307:\d? \"Autonomy\"")

    def test_the_notices(self):
        messages = parse("common/messages/te_pa_messages.txt")
        loc = text("localization/english/te_notifications_l_english.yml")
        for key in ("te_pa_org_disobey_known", "te_pa_org_disobey_unknown", "te_pa_org_parallel_known",
                    "te_pa_org_parallel_unknown", "te_pa_org_cboy", "te_pa_org_csab_known", "te_pa_org_csab_unknown"):
            with self.subTest(notice=key):
                self.assertIn(key, messages)
                for part in ("name", "desc", "tooltip"):
                    self.assertRegex(loc, rf"\n notification_{key}_{part}:\d? \"")

    def test_the_record_and_its_stamps(self):
        from scripts.generators import private_actors_config as cfg
        self.assertEqual(cfg.ORG_RECORD_C, ("te_pa_org_disobey_month", "te_pa_org_parallel_until",
                                            "te_pa_org_parallel_at"))
        self.assertTrue(set(cfg.ORG_RECORD_C) <= set(cfg.MA_MIRROR_FIELDS))
        self.assertTrue(set(cfg.ORG_RECORD_C_STAMPS) <= set(cfg.MA_MONTH_STAMPS))
        self.assertNotIn("te_pa_org_parallel_at", cfg.MA_MONTH_STAMPS)
        for k in ("p", "w", "s", "n"):
            self.assertIn(f"te_pa_{k}_o_auton", cfg.MA_DERIVED_FIELDS)
        # the state's marks move with the months the rule was off, and the walk that shifts them finds them
        # te_pa_orgv_c_state_resume's body, written into the state's resume
        resume = flat(ORGV_EFFECTS, "te_pa_orgv_state_resume")
        core = text("common/scripted_effects/te_pa_core_effects.txt")
        for var in ("te_pa_st_cboy_until", "te_pa_st_csab_until"):
            with self.subTest(stamp=var):
                self.assertIn(var, resume)
                self.assertIn(f"has_variable = {var}", core)

    def test_the_sweep_and_the_teardown_end_it(self):
        self.assertIn("exists = var:te_pa_org_parallel_at", block("common/scripted_effects/te_pa_osa_effects.txt",
                                                               "te_pa_osa_sweep"))
        end = flat("common/scripted_effects/te_pa_osa_effects.txt", "te_pa_osa_sweep")
        self.assertIn("te_pa_ledger_firm = { VERB = 443 }", end)
        self.assertIn("te_pa_orgv_c_parallel_break = yes", end)
        self.assertIn("remove_variable = te_pa_org_parallel_at", block(C_EFFECTS, "te_pa_orgv_c_parallel_break"))
        self.assertIn("has_variable = te_pa_st_disobey_by", block("common/scripted_effects/te_pa_osa_effects.txt", "te_pa_osa_teardown"))
        # te_pa_orgv_c_teardown's body, written into the organizations' teardown
        teardown = flat("common/scripted_effects/te_pa_osa_effects.txt", "te_pa_osa_teardown")
        for name in ("te_pa_org_disobey", "te_pa_org_parallel"):
            self.assertIn(f"MODIFIER = {name}", teardown)

    def test_every_definition_is_made_once(self):
        # a second top-level definition of a name is dropped by the engine without a word
        everything = {}
        for kind in ("script_values", "scripted_effects", "scripted_triggers"):
            for p in (ROOT / "common" / kind).glob("*.txt"):
                for name in re.findall(r"^(\w+) = ", p.read_text(encoding="utf-8-sig"), re.M):
                    everything.setdefault((kind, name), []).append(p.name)
        for rel in (C_VALUES, C_EFFECTS, C_TRIGGERS):
            kind = rel.split("/")[1]
            for name in parse(rel):
                with self.subTest(name=name):
                    self.assertEqual(len(everything[(kind, name)]), 1, everything[(kind, name)])


if __name__ == "__main__":
    unittest.main()
