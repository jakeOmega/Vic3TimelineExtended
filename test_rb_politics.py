"""Regional Blocs slice (a2): the bloc's politics, read-only (plan docs/superpowers/plans/2026-12-10-pa-regional-
blocs.md § Slice (a2)). What is pinned:

- the store (te_rb_politics_nat, te_rb_politics and its helpers) runs once a refresh after the color and before the
  row is stored, writes no effect beyond variables and lists, and no ledger line;
- it reads the groups only through ig_state_pol_strength_share, party membership and its own stored fields, and no
  culture or religion;
- the cards and the state lines read only row fields te_rb_ca_row_copy writes, and state fields the refresh writes;
- no text of the view names a culture or a religion (the identity bar, spec § 2.3): the one culture and the one faith
  it shows (te_rb_pol_heritage, owner 2026-12-11) are read from the bloc's stored fields, never written in, and
  those fields are read by the row copy alone, so the label feeds no mechanic.

Run: .venv/bin/python -m pytest test_rb_politics.py -q
"""

import re
import unittest
from pathlib import Path

from test_rb_blocs import EFFECTS, bare, text, top_level

ROOT = Path(__file__).resolve().parent
STORE = ("te_rb_politics", "te_rb_pol_top", "te_rb_pol_hold", "te_rb_pol_alt",
         "te_rb_pol_trait")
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
        refresh = self.blocks["te_rb_refresh"]
        nat = refresh[refresh.index("save_scope_as = te_rb_ig"):refresh.index("DO = te_rb_politics }")]
        body = "".join(self.blocks[n] for n in STORE) + nat
        self.assertEqual(body.count('"ig_state_pol_strength_share(scope:te_rb_ig)"'), 2)
        self.assertIsNone(re.search(r"\b(culture|religion|cu:|rel:)", body))

    def test_it_runs_between_the_color_and_the_store(self):
        refresh = self.blocks["te_rb_refresh"]
        order = [refresh.index(k) for k in ("te_rb_color", "save_scope_as = te_rb_ig",
                                            "DO = te_rb_politics }", "DO = te_rb_store")]
        self.assertEqual(order, sorted(order))


HERITAGE_KEYS = {"te_pa_ca_rb_hr_cu", "te_pa_ca_rb_hr_cu_tt", "te_pa_ca_rb_hr_rel", "te_pa_ca_rb_hr_rel_tt"}
# The map hover's name line for a bloc named for its faith or its people: the name's stored faith or people only
# (te_rb_st_nm_s, te_rb_st_name_copy's copy of the bloc's te_rb_nm_s), as te_rb_nm_d_faith_* and _people_* read it.
NAME_KEYS = {"te_jmap_tt_rb_nm_faith", "te_jmap_tt_rb_nm_people"}
HERITAGE_FIELDS = ("te_rb_hr_cu_on", "te_rb_hr_rel_on", "te_rb_hr_cu_in", "te_rb_hr_cu_out",
                   "te_rb_hr_rel_in", "te_rb_hr_rel_out")


class TextTest(unittest.TestCase):
    def test_no_text_names_a_culture_or_religion(self):
        for key, value in {**loc_lines("te_pa_ca_rb_"), **loc_lines("te_jmap_tt_rb")}.items():
            if key in HERITAGE_KEYS:
                continue
            with self.subTest(key=key):
                if key in NAME_KEYS:
                    named = re.findall(r"Var\('(\w+)'\)\.Get(Culture|Religion)", value)
                    self.assertEqual(len(named), 1, value)
                    self.assertEqual(named[0][0], "te_rb_st_nm_s", value)
                    value = value.replace(f"Var('te_rb_st_nm_s').Get{named[0][1]}", "")
                self.assertIsNone(re.search(r"(?i)culture|religio|GetCulture|GetReligion", value), value)

    def test_the_heritage_lines_name_only_the_stored_culture_and_faith(self):
        lines = loc_lines("te_pa_ca_rb_hr_")
        self.assertEqual(set(lines), HERITAGE_KEYS)
        for key, value in lines.items():
            with self.subTest(key=key):
                named = re.findall(r"Var\('(\w+)'\)\.Get(Culture|Religion)", value)
                self.assertEqual(len(named), len(re.findall(r"GetCulture|GetReligion", value)), value)
                self.assertLessEqual({v for v, _k in named}, {"te_pa_r_rb_hr_cu", "te_pa_r_rb_hr_rel"})
                # no culture or religion written in: neither a database key nor a getter by name
                self.assertIsNone(re.search(r"\b(cu|rel):|Get(Culture|Religion)\(", value), value)


class HeritageTest(unittest.TestCase):
    """The page's label of what a bloc's people share is description: nothing but the row copy and the self-check
    reads its fields. Faith counts in heritage (owner, 2026-12-11), read only there and by the label."""

    def test_the_fields_feed_no_mechanic(self):
        readers = {}
        for path in ROOT.joinpath("common").rglob("*.txt"):
            for name, body in top_level(path).items():
                for field in HERITAGE_FIELDS:
                    if re.search(r"var:" + field + r"\b|FROM = " + field + r"\b", bare(body)):
                        readers.setdefault(field, set()).add(name)
        # the name reads them as the label does, to name a bloc for its faith or its people (owner, 2026-12-11)
        allowed = {"te_rb_pol_heritage", "te_rb_hr_flag", "te_rb_ca_row_copy", "te_rb_self_checks",
                   "te_rb_nm_try_heritage"}
        for field, names in readers.items():
            with self.subTest(field=field):
                self.assertLessEqual(names, allowed)

    def test_it_runs_in_the_store_and_writes_only_variables(self):
        blocks = top_level(EFFECTS)
        self.assertIn("te_rb_pol_heritage = { N = $N$ }", blocks["te_rb_politics"])
        for name in ("te_rb_pol_heritage", "te_rb_hr_flag"):
            effects = set(re.findall(r"\b((?:add|remove|create|destroy|trigger|set|change|clear)_\w+)\s*=",
                                     blocks[name]))
            with self.subTest(definition=name):
                self.assertLessEqual(effects, {"set_variable", "change_variable", "set_local_variable",
                                               "change_local_variable", "clear_saved_scope"})
                self.assertNotIn("te_pa_ledger", blocks[name])

    def test_faith_is_read_only_by_heritage_and_the_label(self):
        from test_rb_blocs import RB_FILES
        allowed = {"te_rb_profile_religion", "te_rb_rl_weigh", "te_rb_rl_c_share", "te_rb_rl_c_people",
                   "te_rb_aff_culture", "te_rb_hr_rel_people", "te_rb_self_checks", "te_rb_refresh",
                   "te_rb_kr_share",
                   # Regional Diversity's faith term (owner, 2026-12-11): the state religion's share, a generic match
                   "te_rb_div_store", "te_rb_dv_rel_share"}
        for path in RB_FILES:
            for name, body in top_level(path).items():
                if name in allowed:
                    continue
                with self.subTest(definition=name):
                    self.assertIsNone(re.search(r"\breligion", bare(body)), name)



class NameTest(unittest.TestCase):
    """A bloc's name (te_rb_name_all, owner 2026-12-11) may name its faith or its people, as the page's label does:
    only the stored faith and culture, only where the label names them, and nothing reads the name's fields but the
    name itself."""

    CUSTOM = ROOT / "common/customizable_localization/te_pa_custom_loc.txt"

    def test_the_faith_and_people_are_the_stored_ones(self):
        blocks = top_level(EFFECTS)
        self.assertIn("var:te_rb_religion = { save_scope_as = te_rb_nm_cs }", blocks["te_rb_nm_try_faith"])
        self.assertIn("var:te_rb_culture = { save_scope_as = te_rb_nm_cs }", blocks["te_rb_nm_try_people"])
        heritage = blocks["te_rb_nm_try_heritage"]
        self.assertIn("has_variable = te_rb_hr_rel_on", heritage)
        self.assertIn("has_variable = te_rb_hr_cu_on", heritage)
        writers = {n for n, b in blocks.items() if re.search(r"name\s*=\s*te_rb_nm_s\b", b)}
        self.assertEqual(writers, {"te_rb_nm_try"})

    def test_the_name_keys_read_only_the_stored_faith_and_people(self):
        lines = loc_lines("te_rb_nm_d_")
        for key, value in lines.items():
            with self.subTest(key=key):
                for v, _k in re.findall(r"Var\('(\w+)'\)\.Get(Culture|Religion)", value):
                    self.assertIn(v, {"te_pa_r_rb_nm_s", "te_pa_l_rb_nm_s", "te_rb_nm_s"})
                self.assertIsNone(re.search(r"\b(cu|rel):|Get(Culture|Religion)\(", value), value)

    def test_the_name_feeds_no_mechanic(self):
        for path in ROOT.joinpath("common").rglob("*.txt"):
            if path.name in ("te_rb_effects.txt", "te_rb_triggers.txt", "te_pa_ledger_effects.txt",
                             "te_pa_custom_loc.txt", "te_rb_values.txt"):
                continue
            with self.subTest(path=path.name):
                self.assertIsNone(re.search(r"var:te_rb_nm(_s)?\b", bare(text(path))))


class NamingWalkTest(unittest.TestCase):
    """Both naming walks reach every bloc a country can hold. An ordered_ walk's max is a count (min = 0 max = N runs
    on N elements, measured in game 2026-11-28), and at max = 4 with te_rb_cap_max at 5 a country's fifth bloc was
    never named: DAR, RUS and UNA each had one in the owner's exit save of 2026-12-13."""

    def test_the_walks_reach_the_cap(self):
        cap = re.search(r"^te_rb_cap_max = (\d+)", text(ROOT / "common/script_values/te_rb_weights_generated.txt"),
                        re.M)
        self.assertIsNotNone(cap)
        effects = top_level(EFFECTS)
        for name in ("te_rb_name_all", "te_rb_nm_dedupe"):
            with self.subTest(effect=name):
                walk = re.search(r"ordered_in_list = \{.*?\bmax = (\d+)", effects[name], re.S)
                self.assertIsNotNone(walk)
                self.assertGreaterEqual(int(walk.group(1)), int(cap.group(1)))


class NameCopyTest(unittest.TestCase):
    """A copy of a bloc's name part is guarded by that part. The monthly te_rb_nm_ub_n gives every bloc its unit and
    body words, named or not (a country's fifth bloc went unnamed while the naming walk ran on four), so te_rb_nm_b
    stood for a name that wasn't there: the ledger copied the unset
    te_rb_nm into a variable has_variable sees and no read can fetch, and te_rb_nm_unit logged 189 lines (the owner's
    game of 2026-12-13, three of 35 blocs unnamed at the exit save)."""

    COPY = re.compile(r"value\s*=\s*scope:(\w+)\.var:(te_rb_nm\w*)\s*\}")
    # te_rb_nm_dedupe walks the list te_rb_name_one has just named, with the same limit, so every bloc there has one
    NAMED_JUST_BEFORE = {("te_rb_effects.txt", "te_rb_nm_dedupe", "te_rb_nm")}

    def test_each_copy_is_guarded_by_its_part(self):
        seen = 0
        for path in ROOT.joinpath("common").rglob("*.txt"):
            for name, body in top_level(path).items():
                for m in self.COPY.finditer(body):
                    seen += 1
                    if (path.name, name, m.group(2)) in self.NAMED_JUST_BEFORE:
                        continue
                    with self.subTest(file=path.name, effect=name, var=m.group(2)):
                        before = body[max(0, m.start() - 600):m.start()]
                        self.assertRegex(before, r"has_variable\s*=\s*" + m.group(2) + r"\b")
        self.assertGreaterEqual(seen, 8)


if __name__ == "__main__":
    unittest.main()
