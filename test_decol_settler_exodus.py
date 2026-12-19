"""Settler exodus: when a territory leaves an empire, some of the empire's people there go home.

Proposal "Decolonization 3" (approved by the owner, 2026-12-18). A release sends a share of the
settlers to the empire's capital as radicals, a lost war a larger share, and the new country then
answers for those who stayed (decolonization_events.23). The census books each move at both ends
as a known move by a family profile, so a later migration lever can pair source and destination.
These tests hold the pieces together; the move itself is an in-game reading
(docs/testing/colonial-holdings-playtest.md).
"""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
EFFECTS = ROOT / "common/scripted_effects/decol_settler_effects.txt"
VALUES = ROOT / "common/script_values/decol_settler_values.txt"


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
    for m in re.finditer(r"^(decol_exodus_\w+)\s*=\s*(-?[\d.]+)\s*$", _read(VALUES.relative_to(ROOT)), re.M):
        out[m[1]] = float(m[2])
    return out


class TestSettlerExodus(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.effect = _block(_read(EFFECTS.relative_to(ROOT)), r"^decol_settler_exodus\s*=\s*\{")
        cls.decol = _read("common/scripted_effects/decolonization.txt")
        cls.war = _read("common/scripted_effects/decolonization_war_effects.txt")
        cls.events = _read("events/decolonization_events.txt")
        cls.values = _values()

    def test_shares_are_shares(self):
        v = self.values
        for name in ("decol_exodus_share_release", "decol_exodus_share_war", "decol_exodus_share_pushed",
                     "decol_exodus_share_choice", "decol_exodus_radical_share"):
            self.assertGreater(v[name], 0, name)
            self.assertLessEqual(v[name], 1, name)
        # A lost war sends more home than a release; pushing out more than letting each choose.
        self.assertGreater(v["decol_exodus_share_war"], v["decol_exodus_share_release"])
        self.assertGreater(v["decol_exodus_share_pushed"], v["decol_exodus_share_choice"])

    def test_every_independence_path_runs_it(self):
        legacy = _block(self.decol, r"^decol_path_legacy\s*=\s*\{")
        self.assertIn("decol_settler_exodus = { SHARE = decol_exodus_share_release }", legacy)
        bloody = _block(self.war, r"^decol_iw_aftermath_bloody\s*=\s*\{")
        self.assertIn("decol_settler_exodus = { SHARE = decol_exodus_share_war }", bloody)

    def test_slaves_never_move(self):
        self.assertIn("NOT = { is_pop_type = slaves }", self.effect)

    def test_census_books_both_ends(self):
        # The source's side inside the state walk, the destination's once at the capital.
        self.assertIn("te_demog_rs_add = { SIDE = o }", self.effect)
        self.assertIn("te_demog_rs_total = { NAME = te_dg_rs_out }", self.effect)
        self.assertIn("te_demog_rs_add = { SIDE = i }", self.effect)
        self.assertIn("te_demog_rs_total = { NAME = te_dg_rs_in }", self.effect)
        # Organized Colonization's family profile, code 3.
        codes = re.findall(r"name = te_dg_rs_code value = (\d+)", self.effect)
        self.assertEqual(codes, ["3", "3"])
        self.assertEqual(self.effect.count("te_demog_has_census = yes"), 2)

    def test_event_queued_once_with_a_delay(self):
        m = re.search(r"set_variable = decol_exodus_answered\s*trigger_event = \{ id = decolonization_events\.23 days = \d+ \}",
                      self.effect)
        self.assertIsNotNone(m, "the answered mark is set before .23 is queued, so the options' calls don't queue it again")

    def test_event_23(self):
        event = _block(self.events, r"^decolonization_events\.23\s*=\s*\{")
        # Queued with a delay: a trigger would drop it (#1596).
        self.assertNotRegex(event, r"^\ttrigger\s*=", )
        self.assertEqual(event.count("default_option = yes"), 1)
        self.assertIn("decol_settler_exodus = { SHARE = decol_exodus_share_pushed }", event)
        self.assertIn("decol_settler_exodus = { SHARE = decol_exodus_share_choice }", event)
        self.assertIn("event_image", event)


if __name__ == "__main__":
    unittest.main()
