"""Regional Blocs slice (a2): the bloc's politics, read-only (plan docs/superpowers/plans/2026-12-10-pa-regional-
blocs.md § Slice (a2)). What is pinned:

- the store (te_rb_politics_nat, te_rb_politics and its helpers) runs once a refresh after the color and before the
  row is stored, writes no effect beyond variables and lists, and no ledger line;
- it reads the groups only through ig_state_pol_strength_share, party membership and its own stored fields, and no
  culture or religion;
- the cards and the state lines read only row fields te_rb_ca_row_copy writes, and state fields the refresh writes;
- no text of the view names a culture or a religion (the identity bar, spec § 2.3).

Run: .venv/bin/python -m pytest test_rb_politics.py -q
"""

import re
import unittest
from pathlib import Path

from test_rb_blocs import EFFECTS, bare, text, top_level

ROOT = Path(__file__).resolve().parent
STORE = ("te_rb_politics_nat", "te_rb_politics", "te_rb_pol_top", "te_rb_pol_hold", "te_rb_pol_alt",
         "te_rb_pol_traits", "te_rb_pol_trait")
LOC = ROOT / "localization/english/te_miscellaneous_l_english.yml"


def loc_lines(prefix):
    return {m.group(1): m.group(2) for m in re.finditer(r'^ (' + prefix + r'\w*):\d* "(.*)"$', text(LOC), re.M)}


class StoreTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.blocks = top_level(EFFECTS)

    def test_the_store_is_variables_alone(self):
        # no effect on the game: no modifier, event, ledger line or change but to its own variables and lists
        for name in STORE:
            body = self.blocks[name]
            with self.subTest(definition=name):
                effects = set(re.findall(r"\b((?:add|remove|create|destroy|trigger|set|change|clear)_\w+)\s*=", body))
                self.assertLessEqual(effects, {"set_variable", "change_variable", "set_local_variable",
                                               "change_local_variable", "clear_variable_list",
                                               "add_to_variable_list"})
                self.assertNotIn("te_pa_ledger", body)

    def test_the_groups_are_read_through_the_strength_share(self):
        body = "".join(self.blocks[n] for n in STORE)
        self.assertEqual(body.count('"ig_state_pol_strength_share(scope:te_rb_ig)"'), 2)
        self.assertIsNone(re.search(r"\b(culture|religion|cu:|rel:)", body))

    def test_it_runs_between_the_color_and_the_store(self):
        refresh = self.blocks["te_rb_refresh"]
        order = [refresh.index(k) for k in ("te_rb_color", "te_rb_politics_nat = yes",
                                            "DO = te_rb_politics }", "DO = te_rb_store")]
        self.assertEqual(order, sorted(order))


class TextTest(unittest.TestCase):
    def test_no_text_names_a_culture_or_religion(self):
        for key, value in {**loc_lines("te_pa_ca_rb_"), **loc_lines("te_jmap_tt_rb")}.items():
            with self.subTest(key=key):
                self.assertIsNone(re.search(r"(?i)culture|religio|GetCulture|GetReligion", value), value)

    def test_the_state_lines_read_fields_the_refresh_writes(self):
        written = set(re.findall(r"name\s*=\s*(te_rb_\w+)", bare(text(EFFECTS))))
        for key, value in loc_lines("te_pa_ca_rb_").items():
            for var in re.findall(r"State\.MakeScope\.Var\('(\w+)'\)", value):
                with self.subTest(key=key, var=var):
                    self.assertIn(var, written)

    def test_every_trait_code_has_a_word(self):
        words = loc_lines("te_pa_ca_rb_trait_")
        self.assertEqual(sorted(words), [f"te_pa_ca_rb_trait_{c}" for c in range(1, 9)])
        custom = text(ROOT / "common/customizable_localization/te_pa_custom_loc.txt")
        for k in (1, 2):
            self.assertIn(f"te_rb_trait{k} = {{", custom)


if __name__ == "__main__":
    unittest.main()
