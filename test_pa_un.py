"""Private Actors: the UN votes (the systems-integration scoping's UN points 1 and 2; the owner, 2026-12-11: a vote moves
actors once, at the vote, and only the nuclear ban keeps a standing term; docs/systems/mod_systems/private_actors.md
§ Nuclear Weapons and the UN).

A vote's row is a policy-stance row with a topic (private_actors_config.POLICY_STANCES, system "un"): never in force,
so the yearly step skips it. Pinned here:

- the ballot: un_vote_cast_yes, _no and _veto (the one implementation of a ballot for the popup, the chamber and the
  AI) each call te_pa_un_vote inside their wrapper, a veto as a vote against; the reaction's Favor and Grievance by
  the stance's points, its ledger lines and the Year in Brief's kind;
- the lean: un_lean_domestic in un_vote_lean, its snapshot, the position hover's line and the reasons' tallies;
- the ballot's hover names who is for and against.

Run: .venv/bin/python -m pytest test_pa_un.py -q
"""

import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "scripts" / "generators"))

import private_actors_config as cfg  # noqa: E402


def read(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8-sig")


def body(relative: str, name: str) -> str:
    return read(relative).split(f"\n{name} = {{", 1)[1].split("\n}", 1)[0]


def loc() -> dict:
    out = {}
    for path in (ROOT / "localization" / "english").glob("*.yml"):
        out.update(dict(re.findall(r'^ ([\w.]+):\d* "(.*)"', path.read_text(encoding="utf-8-sig"), re.M)))
    return out


CAST = "common/scripted_effects/un_vote_cast_effects.txt"
UN_E = "common/scripted_effects/te_pa_un_effects.txt"
VOTES = tuple(r for r in cfg.POLICY_STANCES if r.topic)


class RowsTest(unittest.TestCase):
    def test_rows(self):
        self.assertGreaterEqual(len(VOTES), 10)
        topics = set(re.findall(r"un_topic_\w+", read("events/un_vote_events.txt")))
        for r in VOTES:
            self.assertEqual(r.system, "un")
            self.assertFalse(r.active)
            self.assertFalse(r.splices)
            self.assertIn(r.topic, topics, r.id)
        self.assertIn("un_topic_nuclear_ban", {r.topic for r in VOTES})
        # the ban also stands as a policy in force (the one standing term)
        self.assertIn("nuclear_ban", {r.id for r in cfg.POLICY_STANCES if r.active})


class BallotTest(unittest.TestCase):
    def test_each_ballot_calls_it(self):
        for name, yes in (("un_vote_cast_yes", "yes"), ("un_vote_cast_no", "no"), ("un_vote_cast_veto", "no")):
            b = body(CAST, name)
            wrapped = b.split("limit = { un_vote_can_cast_ballot = yes }", 1)[1].split("UN_VOTE_BALLOT_ALREADY_CAST_TT")[0]
            self.assertIn(f"te_pa_un_vote = {{ YES = {yes} }}", wrapped, name)

    def test_the_reaction(self):
        b = body(UN_E, "te_pa_un_vote")
        self.assertIn("te_pa_on = yes", b)
        self.assertIn("te_pa_gen_un_vote_tt = yes", b.split("hidden_effect", 1)[0])
        for k in ("every_company", "every_political_movement", "te_pa_un_vote_one = { YES = $YES$ }",
                  "save_scope_as = te_pa_home"):
            self.assertIn(k, b)
        one = body(UN_E, "te_pa_un_vote_one")
        self.assertIn("te_pa_favor_set = { BY = te_pa_un_fv_by WHY = earned }", one)
        self.assertIn("VERB = 457", one)
        self.assertIn("te_pa_pv_griev_add = { BY = te_pa_un_griev_by }", one)
        self.assertIn("VERB = 458", one)
        self.assertEqual(cfg.NUMBERS["un_fv_per_point"], 3)
        self.assertEqual(cfg.NUMBERS["un_griev_per_point"], 0.25)

    def test_the_ledger_and_brief(self):
        keys = loc()
        for k in ("te_pa_ledger_verb_457", "te_pa_ledger_verb_458", "te_pa_brief_line_un", "te_pa_un_sys_tail",
                  "je_un_chamber_position_domestic", "je_un_res_why_yes_domestic", "je_un_res_why_no_domestic"):
            self.assertIn(k, keys)
        note = body("common/scripted_effects/te_pa_brief_effects.txt", "te_pa_brief_note_count")
        self.assertIn("te_pa_brief_count = { K = un }", note)


class LeanTest(unittest.TestCase):
    def test_the_term(self):
        self.assertIn("add = un_lean_domestic", body("common/script_values/un_dossier_values.txt", "un_vote_lean"))
        self.assertIn("set_variable = { name = un_lean_domestic value = un_lean_domestic }",
                      body("common/scripted_effects/un_dossier_effects.txt", "un_lean_snapshot"))
        self.assertIn("te_pa_on = yes", body("common/script_values/te_pa_un_values.txt", "un_lean_domestic"))
        self.assertIn("TERM = domestic",
                      body("common/scripted_effects/un_chamber_display_effects.txt", "un_chamber_position_block"))
        for side in ("yes", "no"):
            self.assertIn(f"un_res_why_{side}_domestic",
                          body("common/scripted_effects/un_dossier_effects.txt", f"un_lean_tally_un_res_{side}"))

    def test_generated_lean_reads_the_sum(self):
        values = read("common/script_values/te_pa_gen_values.txt")
        lean = values.split("\nte_pa_gen_un_lean = {", 1)[1].split("\n}", 1)[0]
        for r in VOTES:
            self.assertIn(f"has_tag = {r.topic} }} has_variable = te_pa_ps_ai_{r.id}", lean)
        effects = read("common/scripted_effects/te_pa_gen_effects.txt")
        for r in VOTES:
            self.assertIn(f"name = te_pa_ps_ai_{r.id}", effects)


class SanctionsTest(unittest.TestCase):
    """The nukes and UN step 3: a sanctioned host troubles foreign concessions while the sanctions last, the verdict
    logs it (ledger 459, the brief's kind 12), and a member's firms with concessions in the target weigh against."""

    def test_trouble_terms(self):
        trouble = body("common/script_values/te_pa_abroad_values.txt", "te_pa_cn_trouble_value")
        self.assertIn("un_sanctions_regime_on = yes } } add = te_pa_cn_t_sanctions", trouble)
        self.assertIn("un_sanctions_voluntary_target_modifier", trouble)
        concept = loc()["concept_te_pa_trouble_desc"]
        self.assertIn("te_pa_cn_t_sanctions'", concept)

    def test_verdict_hooks(self):
        events = read("events/un_vote_events.txt")
        self.assertEqual(events.count("hidden_effect = { te_pa_un_sanction_hit = yes }"), 2)
        self.assertEqual(events.count("te_pa_un_sanction_hit_tt = yes"), 4)
        hit = body("common/scripted_effects/te_pa_un_effects.txt", "te_pa_un_sanction_hit")
        self.assertIn("te_pa_on = yes", hit)
        for n in (1, 2):
            self.assertIn(f"te_pa_cn_log_both = {{ N = {n} VERB = 459 KNOWN = 1 }}", hit)

    def test_ledger_and_brief(self):
        keys = loc()
        self.assertIn("te_pa_ledger_verb_459", keys)
        self.assertIn("te_pa_brief_line_sanct", keys)
        custom = read("common/customizable_localization/te_pa_custom_loc.txt")
        self.assertIn("var:te_pa_l_verb ?= 459 }\n\t\tlocalization_key = te_pa_ledger_verb_459", custom)
        brief = read("common/scripted_effects/te_pa_brief_effects.txt")
        self.assertIn("te_pa_brief_roll_one = { K = sanct CODE = 12 }", brief)
        self.assertIn("local_var:te_pa_br_v = 459 }\n\t\tte_pa_brief_count = { K = sanct }", brief)

    def test_lean(self):
        domestic = body("common/script_values/te_pa_un_values.txt", "un_lean_domestic")
        self.assertIn("has_tag = un_topic_sanctions", domestic)
        self.assertIn("subtract = te_pa_un_cn_lean", domestic)
        lean = body("common/script_values/te_pa_un_values.txt", "te_pa_un_cn_lean")
        self.assertIn("max = te_pa_un_cn_lean_max", lean)
        for n in (1, 2):
            self.assertIn(f"te_pa_un_cn_ours = {{ N = {n} }}", lean)
        ours = body("common/scripted_triggers/te_pa_nk_triggers.txt", "te_pa_un_cn_ours")
        self.assertIn("var:te_pa_c$N$_home ?= root", ours)


if __name__ == "__main__":
    unittest.main()
