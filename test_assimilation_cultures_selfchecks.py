"""Assimilation cultures: the TEMPORARY self-checks and the play-test list.

Four engine facts the system rests on that nobody has read in a game
(docs/superpowers/archive/specs/2026-11-25-assimilation-cultures-design.md, "Unverified"; the third and fourth from Workshop
reports, 2026-12-04 and 2026-12-10):

* ``hc_define_blocks``: the define ALLOW_ASSIMILATION_REQUIRE_HERITAGE_GROUP stops the engine assimilating
  a pop into a culture of another heritage group.
* ``hc_rate_inputs``: from pop scope, the state's assimilation sum includes its country's lines, and the
  per-status assimilation switches read as the Minority Rights laws set them.
* ``hc_community_lift``: ``add_acceptance`` by the negative of ``cultural_acceptance_delta`` lifts a new
  community's penalty to 0, and the lift holds.
* ``hc_redirect``: under Unrestricted, the value form of ``state_cultural_acceptance`` reads, and the pops the
  engine moves within their heritage group have receivers above them that the pass can answer for (#2591).

The script can't run offline, so these tests read its text: each check logs OK and BROKEN with its
numbers, once a game, behind its latch; a degenerate input gives no verdict; each has one hook; and
the play-test list carries a row for each with its fallback.

Delete this file with the checks (the header of te_assimilation_culture_selfcheck_effects.txt lists the rest).

Run: python3 -m pytest test_assimilation_cultures_selfchecks.py
"""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CHECKS = ROOT / "common/scripted_effects/te_assimilation_culture_selfcheck_effects.txt"
EFFECTS = ROOT / "common/scripted_effects/te_assimilation_culture_effects.txt"
ON_ACTIONS = ROOT / "common/on_actions/te_assimilation_culture_on_actions.txt"
PLAYTEST = ROOT / "docs/testing/assimilation-cultures-playtest.md"

# name -> (effect, latch, the guard that keeps a degenerate input from giving a verdict)
CHECKS_BY_NAME = {
    "hc_define_blocks": ("te_hc_chk_define", "te_hc_chk_define_blocks_done",
                         r"local_var:te_hc_chk_same > 0 local_var:te_hc_chk_candidates > 0"),
    "hc_rate_inputs": ("te_hc_chk_rate_inputs", "te_hc_chk_rate_inputs_done",
                       r"owner = \{ NOT = \{ modifier:state_assimilation_mult = 0 \} \}"),
    "hc_community_lift": ("te_hc_chk_lift", "te_hc_chk_community_lift_done",
                          r"global_var:te_hc_chk_lift_culture = \{ culture_has_community_in_state = "
                          r"global_var:te_hc_chk_lift_state \}"),
    "hc_redirect": ("te_hc_chk_redirect", "te_hc_chk_redirect_done",
                    r"OR = \{ local_var:te_hc_placed > 0 local_var:te_hc_unplaced > 0 \}"),
}


def read(path):
    return Path(path).read_text(encoding="utf-8-sig")


def code(path):
    return re.sub(r"#[^\n]*", "", read(path))


def braced(text, header):
    m = re.search(header, text, re.M)
    assert m, header
    depth, i = 1, m.end()
    while depth:
        depth += {"{": 1, "}": -1}.get(text[i], 0)
        i += 1
    return text[m.end():i - 1]


def words(text):
    return " ".join(text.split())


def body(effect):
    return words(braced(code(CHECKS), rf"^{effect}\s*=\s*\{{"))


class VerdictTest(unittest.TestCase):
    def test_each_check_logs_ok_and_broken_with_figures(self):
        for name, (effect, _, _) in CHECKS_BY_NAME.items():
            text = body(effect)
            for verdict in ("OK", "BROKEN"):
                with self.subTest(name=name, verdict=verdict):
                    lines = re.findall(rf'debug_log = "TE_SELF_CHECK {verdict} {name} ([^"]*)"', text)
                    self.assertEqual(len(lines), 1)
                    self.assertIn("GetGlobalVariable('te_hc_chk_", lines[0])
                    self.assertIn("date=[TimeKeeper.GetCurrentDate.GetString]", lines[0])

    def test_each_check_runs_once_behind_its_latch(self):
        for name, (effect, latch, _) in CHECKS_BY_NAME.items():
            with self.subTest(name=name):
                text = body(effect)
                self.assertTrue(text.startswith(f"if = {{ limit = {{ NOT = {{ has_global_variable = {latch} }}"), text[:120])
                self.assertIn(f"set_global_variable = {{ name = {latch} value = yes }}", text)

    def test_the_latch_is_set_only_with_a_line(self):
        # Each check sets its latch three times: beside OK, BROKEN and NOT_JUDGED, and nowhere else.
        for name, (effect, latch, _) in CHECKS_BY_NAME.items():
            with self.subTest(name=name):
                text = body(effect)
                sets = [m.end() for m in re.finditer(re.escape(f"set_global_variable = {{ name = {latch} value = yes }}"), text)]
                self.assertEqual(len(sets), 3)
                for end in sets:
                    self.assertRegex(text[end:end + 60], rf'^ debug_log = "TE_SELF_CHECK (OK|BROKEN|NOT_JUDGED) {name} ')

    def test_ok_needs_something_to_have_been_blocked(self):
        # Review, 2026-11-25: "no pop of another group is assimilating" is true by default where there is none
        # to stop. The OK branch needs candidates, counted by the pass's own test.
        text = body("te_hc_chk_define")
        self.assertIn("if = { limit = { te_hc_pop_taken = yes } change_local_variable = { name = te_hc_chk_candidates add = 1 } }", text)
        ok = text.index('debug_log = "TE_SELF_CHECK OK hc_define_blocks')
        self.assertIn("local_var:te_hc_chk_same > 0 local_var:te_hc_chk_candidates > 0", text[ok - 260:ok])
        # The pass's test reads these two scopes, so the walk saves them under the pass's names.
        self.assertIn("every_country = { save_temporary_scope_as = te_hc_owner", text)
        self.assertIn("save_temporary_scope_as = te_hc_state", text)

    def test_the_rate_check_judges_only_a_state_with_no_line_of_its_own(self):
        # Review, 2026-11-25: a state's own decree or obstinance makes its read non-zero whether or not the
        # country's line reached it. OK is the state's read equal to the country's.
        text = body("te_hc_chk_rate_inputs")
        ok = text.index('debug_log = "TE_SELF_CHECK OK hc_rate_inputs')
        self.assertIn("global_var:te_hc_chk_state_mult = global_var:te_hc_chk_country_mult", text[ok - 200:ok])
        self.assertIn("global_var:te_hc_chk_rate_tries >= 200", text)
        self.assertEqual(len(re.findall(r'debug_log = "TE_SELF_CHECK NOT_JUDGED hc_rate_inputs ', text)), 1)

    def test_a_degenerate_input_gives_no_verdict(self):
        for name, (effect, _, guard) in CHECKS_BY_NAME.items():
            with self.subTest(name=name):
                self.assertRegex(body(effect), guard)

    def test_the_define_check_stops_walking_the_world(self):
        # No same-group pop assimilating: three tries, then a NOT_JUDGED line and the latch.
        text = body("te_hc_chk_define")
        self.assertIn("global_var:te_hc_chk_define_armed >= 3", text)
        self.assertEqual(len(re.findall(r'debug_log = "TE_SELF_CHECK NOT_JUDGED hc_define_blocks ', text)), 1)

    def test_the_define_check_waits_thirty_days(self):
        text = body("te_hc_chk_define")
        self.assertIn("set_global_variable = { name = te_hc_chk_define_wait value = yes days = 30 }", text)

    def test_the_printed_globals_are_removed(self):
        text = words(code(CHECKS))
        printed = set(re.findall(r"GetGlobalVariable\('(te_hc_chk_\w+)'\)", text))
        self.assertTrue(printed)
        for name in printed:
            with self.subTest(name=name):
                self.assertIn(f"remove_global_variable = {name}", text)

    def test_a_global_is_read_only_after_it_is_known_to_exist(self):
        # te_hc_chk_define_armed is the one global read in a limit that an earlier pulse set.
        text = body("te_hc_chk_define")
        read_at = text.index("global_var:te_hc_chk_define_armed >= 3")
        guard_at = text.index("has_global_variable = te_hc_chk_define_armed NOT = { has_global_variable = te_hc_chk_define_wait }")
        self.assertLess(guard_at, read_at)


class LiftCheckTest(unittest.TestCase):
    def test_it_arms_only_on_a_new_communitys_penalty(self):
        # A delta near 0 lifted to 0 shows nothing: only one below -20, a new community's -40 or most of it.
        text = body("te_hc_chk_lift_before")
        self.assertIn("NOT = { has_global_variable = te_hc_chk_community_lift_done } "
                      "NOT = { has_global_variable = te_hc_chk_lift_armed } te_hc_lift_delta < -20", text)
        for kept in ("te_hc_chk_lift_before", "te_hc_chk_lift_state", "te_hc_chk_lift_culture"):
            self.assertIn(f"set_global_variable = {{ name = {kept} value = ", text)

    def test_it_reads_again_in_the_same_effect_and_waits_thirty_days(self):
        text = body("te_hc_chk_lift_after")
        self.assertTrue(text.startswith("if = { limit = { local_var:te_hc_chk_lift_now = 1 }"), text[:80])
        self.assertIn("set_global_variable = { name = te_hc_chk_lift_seen value = te_hc_lift_delta }", text)
        self.assertIn("set_global_variable = { name = te_hc_chk_lift_wait value = yes days = 30 }", text)

    def test_ok_is_the_lift_holding_a_month_later(self):
        text = body("te_hc_chk_lift")
        ok = text.index('debug_log = "TE_SELF_CHECK OK hc_community_lift')
        self.assertIn("global_var:te_hc_chk_lift_later >= -2", text[ok - 160:ok])
        self.assertIn("has_global_variable = te_hc_chk_lift_armed NOT = { has_global_variable = te_hc_chk_lift_wait }",
                      text)
        self.assertIn("global_var:te_hc_chk_lift_tries >= 5", text)
        self.assertEqual(len(re.findall(r'debug_log = "TE_SELF_CHECK NOT_JUDGED hc_community_lift ', text)), 1)

    def test_the_two_calls_stand_either_side_of_the_add(self):
        lift = words(braced(code(EFFECTS), r"^te_hc_lift_community\s*=\s*\{"))
        self.assertRegex(lift, r"te_hc_chk_lift_before = yes add_acceptance = \{ target = scope:te_hc_lift "
                               r"value = \{ value = 0 subtract = te_hc_lift_delta \} \} te_hc_chk_lift_after = yes")
        text = words(code(EFFECTS))
        self.assertEqual(text.count("te_hc_chk_lift_before = yes"), 1)
        self.assertEqual(text.count("te_hc_chk_lift_after = yes"), 1)


class RedirectCheckTest(unittest.TestCase):
    def test_broken_is_a_read_of_nothing_or_no_move_placed(self):
        # Review, 2026-12-12: a read that gives one figure for every culture places nothing (a source must read
        # strictly below its receivers), so placed 0 is BROKEN, not a pass.
        text = body("te_hc_chk_redirect")
        broken = text.index('debug_log = "TE_SELF_CHECK BROKEN hc_redirect')
        self.assertIn("OR = { global_var:te_hc_chk_rd_host = 0 global_var:te_hc_chk_rd_placed = 0 }",
                      text[broken - 200:broken])
        ok = text.index('debug_log = "TE_SELF_CHECK OK hc_redirect')
        self.assertIn("else_if = { limit = { global_var:te_hc_chk_rd_unplaced = 0 }", text[ok - 160:ok])
        self.assertIn("scope:te_hc_host = { save_temporary_scope_as = te_hc_rcand } "
                      "set_global_variable = { name = te_hc_chk_rd_host value = te_hc_rcand_acceptance }", text)
        self.assertIn("global_var:te_hc_chk_rd_tries >= 20", text)
        self.assertEqual(len(re.findall(r'debug_log = "TE_SELF_CHECK NOT_JUDGED hc_redirect ', text)), 1)

    def test_it_is_one_call_after_the_redirects_and_before_the_list_is_emptied(self):
        text = words(code(EFFECTS))
        self.assertEqual(text.count("te_hc_chk_redirect = yes"), 1)
        flows = words(braced(code(EFFECTS), r"^te_hc_redirect_flows\s*=\s*\{"))
        self.assertRegex(flows, r"te_hc_redirect = \{ G = southeast_asian \} te_hc_chk_redirect = yes "
                                r"if = \{ limit = \{ has_variable_list = te_hc_rcands \} "
                                r"clear_variable_list = te_hc_rcands \}$")


class HookTest(unittest.TestCase):
    def test_the_define_and_lift_checks_ride_the_global_monthly_pulse(self):
        text = code(ON_ACTIONS)
        pulse = words(braced(text, r"^on_monthly_pulse\s*=\s*\{"))
        self.assertEqual(pulse, "on_actions = { te_hc_chk_define_on_action te_hc_chk_lift_on_action }")
        action = words(braced(text, r"^te_hc_chk_define_on_action\s*=\s*\{"))
        self.assertEqual(action, "effect = { te_hc_chk_define = yes }")
        action = words(braced(text, r"^te_hc_chk_lift_on_action\s*=\s*\{"))
        self.assertEqual(action, "effect = { te_hc_chk_lift = yes }")

    def test_the_rate_check_is_one_call_at_the_top_of_the_conversion(self):
        text = words(code(EFFECTS))
        self.assertEqual(text.count("te_hc_chk_rate_inputs = yes"), 1)
        convert = words(braced(code(EFFECTS), r"^te_hc_convert_pop\s*=\s*\{"))
        self.assertTrue(convert.startswith("te_hc_chk_rate_inputs = yes"), convert[:80])

    def test_no_other_file_calls_a_check(self):
        for path in sorted((ROOT / "common").rglob("*.txt")) + sorted((ROOT / "events").rglob("*.txt")):
            if path in (CHECKS, EFFECTS, ON_ACTIONS):
                continue
            self.assertNotRegex(code(path), r"\bte_hc_chk_", path.name)


class PlaytestListTest(unittest.TestCase):
    def test_each_check_has_a_row_with_a_fallback(self):
        text = read(PLAYTEST)
        table = text[text.index("## Self-checks"):text.index("## What only the game shows")]
        for name in CHECKS_BY_NAME:
            with self.subTest(name=name):
                rows = [line for line in table.splitlines() if line.startswith("|") and name in line]
                self.assertEqual(len(rows), 1)
                cells = [cell.strip() for cell in rows[0].strip("|").split("|")]
                self.assertEqual(len(cells), 3)
                self.assertTrue(cells[2], "the fallback cell is empty")

    def test_the_list_names_the_files_to_delete(self):
        text = read(PLAYTEST)
        self.assertIn(CHECKS.name, text)
        self.assertIn("te_hc_chk_define_on_action", text)
        self.assertIn("te_hc_chk_lift_on_action", text)
        self.assertIn("te_hc_redirect", text)


if __name__ == "__main__":
    unittest.main()
