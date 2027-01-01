"""Home rule: a territory leaves as the empire's protectorate (proposal "Decolonization 4", D8).

The player's Release popup (decolonization_events.402) and a declaration (.70) each offer it, through
decol_home_rule, which forms the country and makes it a protectorate the same day. These tests hold the
pieces together; the pact itself is read in game by the decol_home_rule self-check.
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


def _options(event):
    out = {}
    for m in re.finditer(r"^\toption\s*=\s*\{", event, re.M):
        body = event[m.end():_close(event, m.end())]
        name = re.search(r"name\s*=\s*(\S+)", body)[1]
        out[name] = body
    return out


class TestHomeRule(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.decol = _read("common/scripted_effects/decolonization.txt")
        cls.effect = _block(cls.decol, r"^decol_home_rule\s*=\s*\{")
        cls.events = _read("events/decolonization_events.txt")

    def test_forms_then_pacts(self):
        form = self.effect.index("form_decolonized_country = yes")
        pact = self.effect.index("create_diplomatic_pact")
        self.assertLess(form, pact)
        self.assertRegex(self.effect, r"create_diplomatic_pact = \{\s*country = scope:decolonized_new_country\s*type = protectorate\s*\}")
        # The release kind is on us only while the country forms.
        self.assertLess(self.effect.index("set_variable = decolonization_path_home_rule"), form)
        self.assertLess(form, self.effect.index("remove_variable = decolonization_path_home_rule"))

    def test_no_full_release_rewards(self):
        self.assertNotIn("decol_chosen_release_rewards", self.effect)
        self.assertNotIn("decol_record_chosen_release", self.effect)

    def test_both_events_offer_it(self):
        for event_id, option in (("402", "decolonization_events.402.e"), ("70", "decolonization_events.70.g")):
            event = _block(self.events, r"^decolonization_events\." + event_id + r"\s*=\s*\{")
            body = _options(event)[option]
            self.assertIn("decol_home_rule = yes", body, option)
            self.assertIn("save_scope_as = decol_hr_state", body, option)
            self.assertIn("is_subject = no", body, option)
            self.assertNotIn("default_option", body, option)

    def test_settlers_stay(self):
        legacy = _block(self.decol, r"^decol_path_legacy\s*=\s*\{")
        exodus = legacy.index("decol_settler_exodus = { SHARE = decol_exodus_share_release }")
        guard = legacy.rindex("decolonization_path_home_rule", 0, exodus)
        self.assertLess(guard, exodus)

    def test_no_contagion_in_rival_empires(self):
        # 2027-01-01: the territory stays in its empire. In the walk's limit, so the yearly slot
        # (decol_liberation_contagion, set in its body) isn't used up either.
        path = _block(self.decol, r"^apply_decolonization_path\s*=\s*\{")
        walk = _block(path, r"every_country\s*=\s*\{(?=\s*limit = \{\s*has_journal_entry = je_colonial_empire)")
        limit = _block(walk, r"limit\s*=\s*\{")
        self.assertIn("NOT = { scope:decolonizing_parent ?= { has_variable = decolonization_path_home_rule } }", limit)
        self.assertNotIn("set_variable = { name = decol_liberation_contagion", limit)
        self.assertEqual(path.count("set_variable = { name = decol_liberation_contagion"), 1)
        self.assertIn("set_variable = { name = decol_liberation_contagion", walk)


if __name__ == "__main__":
    unittest.main()
