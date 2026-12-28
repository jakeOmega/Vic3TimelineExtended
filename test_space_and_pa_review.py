"""The bugs the 2026-12-25 line-by-line review of the space systems' and Private Actors' script found, each held to
its fix (the generated files' own tests hold them to their generators)."""
import os
import re
import unittest

REPO = os.path.dirname(os.path.abspath(__file__))
EFFECTS = "common/scripted_effects/"
VALUES = "common/script_values/"


def _read(rel):
    with open(os.path.join(REPO, rel), encoding="utf-8-sig") as f:
        return f.read()


def _block(text, name):
    """The body of the top-level block `name`, comments out and whitespace flattened."""
    body = re.search(rf"(?ms)^{re.escape(name)} = \{{(.*?)^\}}", text).group(1)
    return " ".join(re.sub(r"#[^\n]*", "", body).split())


class SpaceReviewTest(unittest.TestCase):
    def test_a_lost_occupied_world_is_counted_down(self):
        recount = "set_variable = { name = sr_colony_count value = sr_sites_held_count }"
        month = _block(_read(EFFECTS + "sr_site_effects.txt"), "sr_sites_global_monthly")
        self.assertIn(recount, month.split("sr_sites_monthly = yes", 1)[1])
        transfer = _block(_read(EFFECTS + "sr_sites_generated.txt"), "sr_site_transfer")
        self.assertIn(recount, transfer.split("scope:sr_site_from_$KEY$ ?=", 1)[1])

    def test_the_panel_s_window_verdict_follows_the_colony_rule(self):
        values = _read(VALUES + "sr_launch_windows_generated.txt")
        loc = _read("localization/english/te_miscellaneous_l_english.yml")
        bodies = re.findall(r"(?m)^sr_window_disp_verdict_(\w+) = ", values)
        self.assertEqual(len(bodies), 16)
        reach = _block(values, "sr_window_reach_wait")
        for b in bodies:
            with self.subTest(body=b):
                self.assertIn(f"sr_colonies_contested_enabled = yes sr_launch_target_departs_paid = {{ BODY = {b} }}",
                              _block(values, f"sr_window_disp_verdict_{b}"))
                self.assertIn(f"value = sr_window_wait_months_{b}", _block(values, f"sr_window_disp_months_saved_{b}"))
                line = re.search(rf"(?m)^ sr_window_line_verdict_{b}:0 .*$", loc).group(0)
                self.assertIn(f"'sr_window_disp_months_saved_{b}'", line)
                self.assertIn(f"sr_window_reach_{b} = 1 }} max = sr_window_wait_months_{b}", reach)

    def test_a_new_battlestation_starts_full(self):
        refresh = _block(_read(EFFECTS + "sr_fleet_combat_effects.txt"), "sr_fl_ws_refresh")
        self.assertIn("if = { limit = { NOT = { has_variable = sr_battlestation_strength } } "
                      "set_variable = { name = sr_battlestation_strength value = sr_battlestation_full } } else = {",
                      refresh)

    def test_an_escort_that_boards_last_gets_its_turn(self):
        text = _read(EFFECTS + "sr_space_forces_effects.txt")
        for name in ("sr_fl_board_first_at", "sr_fl_board_last_at"):
            with self.subTest(effect=name):
                self.assertNotIn("ai_military", _block(text, name))

    def test_one_garrison_out_of_reach_does_not_stop_the_next(self):
        send = _block(_read(EFFECTS + "sr_fleets_generated.txt"), "sr_fl_ai_send_garrisons")
        self.assertIsNone(re.search(r"else_if = \{ limit = \{ [^}]*sr_loc_garrison_due_", send))
        self.assertEqual(send.count("local_var:sr_fl_ai_garrisoned = 0 sr_loc_garrison_due_"),
                         len(set(re.findall(r"sr_loc_garrison_due_(\w+)", send))) - 1)
        orders = send.count("sr_fl_dispatch = {") + send.count("sr_fl_land_at = {")
        self.assertEqual(send.count("name = sr_fl_ai_garrisoned value = 1"), orders)

    def test_the_pace_shown_reaches_the_lowest_rank_s(self):
        """sr_progress is at least 0.5 before the rank's factor, 0.5 at its lowest."""
        text = _read(VALUES + "space_race_values.txt")
        rates = re.findall(r"(?m)^sr_pace_rate_\w+", text)
        self.assertEqual(len(rates), 7)
        for name in rates:
            self.assertEqual(_block(text, name), "value = sr_progress min = 0.25")


class PrivateActorsReviewTest(unittest.TestCase):
    def test_settled_terms_start_from_none(self):
        body = _block(_read(EFFECTS + "te_pa_org_pt_effects.txt"), "te_pa_org_tk_set")
        for code in sorted(set(re.findall(r"te_pa_org_tk_(\d) value = 1", body))):
            self.assertIn(f"te_pa_org_tk_{code} value = 0", body.split("if = {", 1)[0])

    def test_a_pledge_s_marks_drop_together_when_its_organization_takes_power(self):
        text = _read(EFFECTS + "te_pa_org_effects.txt")
        for mark in ("law", "until", "ext"):
            self.assertIn(f"te_pa_drop = {{ VAR = te_pa_mam_org_pl_{mark}_$MV$ }}", text)

    def test_a_firm_s_secret_side_money_goes_with_its_side(self):
        check = _block(_read(EFFECTS + "te_pa_core_effects.txt"), "te_pa_gen_ver_check")
        self.assertIn("te_pa_drop = { VAR = te_pa_side_spent } te_pa_drop = { VAR = te_pa_side_hidden }", check)
        back = _block(_read(EFFECTS + "te_pa_politics_effects.txt"), "te_pa_do_back_side")
        self.assertLess(back.index("te_pa_drop = { VAR = te_pa_side_hidden }"), back.index("name = te_pa_side_sign value"))

    def test_counter_polarization_is_told_only_once_it_bites(self):
        quarter = _block(_read(EFFECTS + "te_pa_pv_effects.txt"), "te_pa_pv_counter_quarter")
        self.assertIn("var:te_pa_pv_counter_w >= te_pa_pv_counter_note_at NOT = { has_variable = te_pa_pv_counter_on }", quarter)

    def test_an_exposed_network_s_privilege_is_not_called_imposed(self):
        loc = _read("localization/english/te_pa_generated_l_english.yml")
        word = {m[1]: m[2] for m in re.finditer(r'(?m)^ te_pa_pvgen_(\w+)_word:0 "(.*)"$', loc)}
        self.assertIn("te_pa_pvgen_trc_word_on", word["trc"])
        self.assertIn("te_pa_pvg_word_imp", word["thr"])


if __name__ == "__main__":
    unittest.main()
