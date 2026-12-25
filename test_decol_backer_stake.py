"""A backer's stake (proposal "Decolonization 2"): a great power that armed a colony's rebels keeps a stake.

decol_iw_begin_arming records it, the monthly payment counts what was sent, and the month the payments stop
decolonization_events.24 settles it: the arms left in the region (decol_arms_leak_modifier and the te_crim
Opportunity term te_crim_o_arms), and, if the rebels are free, relations, an obligation and a chance of the
Patron's Price (.25, .26) years later. These tests hold the pieces together; the count is read in game by the
decol_stake_sent self-check.
"""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def _strip(text):
    return re.sub(r'("[^"\n]*")|#[^\n]*', lambda m: m[1] or "", text)


def _read(rel):
    return _strip((ROOT / rel).read_text(encoding="utf-8-sig"))


def _close(text, start):
    depth, i = 1, start
    while depth and i < len(text):
        depth += {"{": 1, "}": -1}.get(text[i], 0)
        i += 1
    return i


def _block(text, pattern):
    m = re.search(pattern, text, re.M)
    assert m, pattern
    return text[m.end():_close(text, m.end())]


def _values():
    out = {}
    for m in re.finditer(r"^(\w+) = (-?[\d.]+)\s*$", _read("common/script_values/decol_stake_values.txt"), re.M):
        out[m[1]] = float(m[2])
    return out


class TestBackerStake(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.events = _read("events/decolonization_events.txt")
        cls.settle = _block(cls.events, r"^decolonization_events\.24\s*=\s*\{")
        cls.due = _block(cls.events, r"^decolonization_events\.25\s*=\s*\{")
        cls.price = _block(cls.events, r"^decolonization_events\.26\s*=\s*\{")
        cls.begin = _block(_read("common/scripted_effects/decolonization_war_effects.txt"),
                           r"^decol_iw_begin_arming\s*=\s*\{")
        cls.on_actions = _read("common/on_actions/extra_on_actions.txt")

    def test_arming_records_the_stake(self):
        for var in ("decol_iw_stake_in", "decol_iw_stake_metropole", "decol_iw_stake_sent", "decol_iw_stake_state", "decol_iw_stake_region"):
            self.assertIn(f"name = {var}", self.begin)

    def test_payment_counts_and_end_settles(self):
        self.assertIn("change_variable = { name = decol_iw_stake_sent add = var:decol_iw_arms_sum }", self.on_actions)
        end = self.on_actions.index("remove_variable = decol_iw_arms_sum")
        self.assertIn("decolonization_events.24", self.on_actions[end:end + 400])

    def test_new_arming_waits_for_the_old_stake(self):
        start = self.events.index("name = decolonization_events.74.b")
        option = self.events[start:start + 600]
        self.assertIn("NOT = { has_variable = decol_iw_stake_in }", option)

    def test_settle_is_hidden_and_clears(self):
        self.assertIn("hidden = yes", self.settle)
        for var in ("decol_iw_stake_in", "decol_iw_stake_metropole", "decol_iw_stake_state", "decol_iw_stake_region",
                    "decol_iw_stake_sent", "decol_iw_stake_scale"):
            self.assertIn(f"remove_variable = {var}", self.settle)

    def test_leak_on_capital_and_neighbours(self):
        self.assertIn("decol_leave_arms_at = { STATE = decol_iw_stake_state REGION = decol_iw_stake_region }", self.settle)
        at = _block(_read("common/scripted_effects/decolonization_war_effects.txt"), r"^decol_leave_arms_at\s*=\s*\{")
        # a state the peace merged away has no owner: a standing part of its region takes the arms
        self.assertIn("var:$STATE$ ?= { exists = owner }", at)
        self.assertIn("random_scope_state", at)
        self.assertEqual(at.count("decol_leave_arms_behind = yes"), 2)
        proxy = _read("common/scripted_effects/te_proxy_war_effects.txt")
        self.assertIn("decol_leave_arms_at = { STATE = te_px_state REGION = te_px_region }", proxy)
        self.assertIn("remove_variable = te_px_region", proxy)
        leak = _block(_read("common/scripted_effects/decolonization_war_effects.txt"),
                      r"^decol_leave_arms_behind\s*=\s*\{")
        self.assertEqual(leak.count("name = decol_arms_leak_modifier"), 2)
        self.assertEqual(leak.count("remove_modifier = decol_arms_leak_modifier"), 2)
        self.assertIn("every_neighbouring_state", leak)
        self.assertEqual(leak.count("name = decol_arms_leak value = decol_stake_leak_now"), 2)

    def test_free_rebels_owe_the_backer(self):
        self.assertIn("set_owes_obligation_to = { country = scope:decol_stake_backer setting = yes }", self.settle)
        self.assertIn("decol_stake_relations_opposed", self.settle)
        self.assertIn("decol_stake_relations_aligned", self.settle)

    def test_delayed_event_has_no_trigger(self):
        # A delayed trigger_event re-checks its trigger when queued and fired (scripting_best_practices.md).
        self.assertNotRegex(self.due, r"^\ttrigger\s*=", )
        self.assertIn("decolonization_events.26", self.due)
        self.assertIn("country_has_opposed_ideology", self.price)
        self.assertIn("event_image", self.price)
        self.assertIn("default_option = yes", self.price)

    def test_numbers(self):
        v = _values()
        self.assertGreater(v["decol_stake_relations_aligned"], v["decol_stake_relations_opposed"])
        self.assertLessEqual(v["decol_stake_blowback_chance_full"], 100)
        self.assertLess(v["decol_stake_blowback_days_short"], v["decol_stake_blowback_days_mid"])
        self.assertLess(v["decol_stake_blowback_days_mid"], v["decol_stake_blowback_days_long"])

    def test_crime_term(self):
        crim = _read("common/scripted_effects/te_crim_effects.txt")
        terms = _block(crim, r"^te_crim_terms\s*=\s*\{")
        self.assertIn("set_variable = { name = te_crim_o_arms value = te_crim_o_arms_now }", terms)
        self.assertIn("add = var:te_crim_o_arms", terms)
        self.assertIn("FROM = te_crim_o_arms TO = te_pa_r_crim_o_arms", crim)
        self.assertIn("var:decol_arms_leak", _read("common/script_values/te_crim_values.txt"))
        loc = (ROOT / "localization/english/te_miscellaneous_l_english.yml").read_text(encoding="utf-8-sig")
        self.assertIn("te_pa_r_crim_o_arms", loc)


if __name__ == "__main__":
    unittest.main()
