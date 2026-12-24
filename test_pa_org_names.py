"""Private Actors organizations, slice C: the National organization's names and where they show
(docs/superpowers/specs/2026-12-01-pa-organizations-design.md § 12.2, § 12.4, § 21.10, § 21.13).

The generator writes a kind's names only once its types are built (ORG_BUILT, which the slot slice grows), so these
tests build the National types' names with them counted as built. Pinned:

- the template: "who" is the National organization's alone and all of its parts take it, and the generator refuses
  another arrangement (the widgets leave the country's adjective out for that archetype alone);
- [Who] by type (§ 21.10): the cultural minority and the slave revolt read their culture, the religious minority and
  the Muslim nationalists their faith, from the display copy a row or a ledger line holds; the Hindu nationalists,
  the pan-national types and the Cossacks are named by their cause, each with a word that renders, and the
  pan-national types' does not end in "National";
- the generated keys: te_pa_org_who_c picks each type's word by its number, and the culture's or the faith's name off
  the copy (te_pa_r_who, te_pa_l_who) by the type's number; a notice's name (te_pa_org_name_cn) reads the copy staged
  on the country, a petition's alert names a people's organization by its movement, and a ledger line's other
  organization never reads a copy no line holds;
- the deny list (§ 12.4): every National part with every culture's and faith's name, vanilla's and the mod's, and
  every cause's word, stays clear of the real organizations;
- the widgets: the row's hover and the page's name leave the adjective out for the archetype the generator names,
  by its number;
- the display copies (§ 13.4 (a)): stored from the movement's own culture or religion link by its people
  (te_pa_gen_org_people), on the row, the ledger line and the country's notice stage, and read by no script.

Run: .venv/bin/python -m pytest test_pa_org_names.py -q
"""

import contextlib
import dataclasses
import re
import unittest
from unittest import mock

from test_pa_org import (DENYLIST, ROOT, block, cfg, denied, gen, generic_words, norm, people_names, plan,
                         rendered, text)
from gui_test_helpers import pa_gui

ORG_EFFECTS = "common/scripted_effects/te_pa_org_effects.txt"
PT_EFFECTS = "common/scripted_effects/te_pa_org_pt_effects.txt"
MISC_LOC = "localization/english/te_miscellaneous_l_english.yml"
CULTURE = ("movement_cultural_minority", "movement_slave_revolt")
RELIGION = ("movement_religious_minority", "movement_muslim_nationalist", "movement_pan_religious")
# The plain National organization's faiths (slice C): the pan-religious type (slice E) is its Faith flavor, which draws
# parts of its own
RELIGION_C = RELIGION[:2]
NAMED = ("movement_hindu_nationalist", "movement_india_pan_national", "movement_german_national",
         "movement_italian_national", "movement_yugoslav_national", "movement_dominican_national", "movement_cossack")


@contextlib.contextmanager
def national_built():
    """The National types counted as built and as hosted (the slot slice adds them to ORG_BUILT and the hosting)."""
    built = tuple(dict.fromkeys((*cfg.ORG_BUILT, *cfg.ORG_NATIONAL_C)))
    hosted = gen.ma_debug_hosted
    with mock.patch.object(cfg, "ORG_BUILT", built), \
            mock.patch.object(gen, "ma_debug_hosted", lambda p: set(hosted(p)) | set(cfg.ORG_NATIONAL_C)):
        yield


def entry(source: str, name: str) -> str:
    m = re.search(rf"^{re.escape(name)} = \{{.*?^\}}", source, re.M | re.S)
    assert m, f"no {name}"
    return m.group(0)


def texts(entry_source: str) -> list[tuple[str, str]]:
    """A custom loc entry's (trigger, key) pairs in order; the trigger "" for its fallback."""
    out = []
    for m in re.finditer(r"text = \{\s*(?:trigger = \{ (.*?) \}\s*)?localization_key = (\S+)\s*\}", entry_source,
                         re.S):
        out.append((m.group(1) or "", m.group(2)))
    return out


class TemplateTest(unittest.TestCase):
    def test_who_is_the_national_template_and_its_alone(self):
        for n, part in enumerate(cfg.ORG_NAME_PARTS, 1):
            with self.subTest(part=n):
                self.assertEqual(part.template == "who", part.archetype == gen.ORG_NO_ADJ_ARCH)
        self.assertEqual(gen.ORG_NO_ADJ_ARCH, "national")

    def test_the_national_types_build_with_their_names(self):
        with national_built():
            gen.org_check(plan())
            self.assertIn(("national", None), gen.org_built_kinds())

    def test_the_generator_refuses_a_who_part_elsewhere_or_an_adjective_for_the_national(self):
        parts = list(cfg.ORG_NAME_PARTS)
        union = next(i for i, p in enumerate(parts) if p.archetype == "union")
        national = next(i for i, p in enumerate(parts) if p.archetype == "national")
        for i, template in ((union, "who"), (national, "adj")):
            with self.subTest(part=parts[i].text, template=template), national_built():
                broken = parts[:i] + [dataclasses.replace(parts[i], template=template)] + parts[i + 1:]
                with mock.patch.object(cfg, "ORG_NAME_PARTS", tuple(broken)):
                    with self.assertRaises(ValueError):
                        gen.org_check(plan())

    def test_the_who_lists_name_national_types(self):
        for m in (*cfg.ORG_WHO_BY_NAME, *cfg.ORG_WHO_NAMES):
            self.assertEqual(cfg.ORG_ARCHETYPE[m][0], "national", m)
            self.assertIn(m, cfg.ORG_NATIONAL_C, m)


class WhoTest(unittest.TestCase):
    def test_each_type_reads_its_people_or_its_cause(self):
        """§ 21.10's table."""
        with national_built():
            self.assertEqual(tuple(gen.org_who_types(plan(), "culture")), CULTURE)
            self.assertEqual(tuple(gen.org_who_types(plan(), "religion")), RELIGION)
            self.assertEqual(sorted(gen.org_who_types(plan(), "name")), sorted(NAMED))

    def test_a_cause_has_a_word_and_it_does_not_double_national(self):
        for m in NAMED:
            with self.subTest(movement=m):
                word = rendered(gen.org_who_text(plan(), m))
                self.assertTrue(word and "$" not in word and "[" not in word, word)
                self.assertFalse(word.endswith("National"), f"{m}: \"{word} National Union\" doubles the word")
        self.assertEqual(rendered(gen.org_who_text(plan(), "movement_cossack")), "Cossack")
        self.assertEqual(rendered(gen.org_who_text(plan(), "movement_hindu_nationalist")), "Hindu Nationalist")

    def test_the_people_names_are_read(self):
        cultures, religions = people_names("culture"), people_names("religion")
        self.assertGreater(len(cultures), 300)
        self.assertIn("North German", cultures)
        self.assertGreaterEqual(len(religions), 17)
        self.assertIn("Catholic", religions)
        self.assertFalse(any("[" in n or "$" in n for n in cultures | religions))


class GeneratedKeysTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with national_built():
            cls.loc = gen.org_loc_entries(plan())
            cls.custom = gen.render_org_custom_loc(plan())
            cls.parts = [n for n, _p in gen.org_parts(("national", None), False) + gen.org_parts(("national", None), True)]

    def number(self, m: str) -> int:
        return plan().movement_index(m)

    def test_each_national_part_splices_who(self):
        for n in self.parts:
            self.assertRegex(self.loc[f"te_pa_oname_{n}"], r"^0 \"\[ScriptContainer\.GetCustom\('te_pa_org_who_c'\)\] ")

    def test_who_picks_a_word_by_type_and_a_people_off_the_copy(self):
        who = texts(entry(self.custom, "te_pa_org_who_c"))
        by_key = dict((k, t) for t, k in who)
        for m in NAMED:
            n = self.number(m)
            self.assertEqual(by_key[f"te_pa_oname_who_{m}"], f"OR = {{ var:te_pa_r_mvn ?= {n} var:te_pa_l_mvn ?= {n} }}")
        for holder in ("r", "l"):
            for letter, types in (("c", CULTURE), ("r", RELIGION)):
                trigger = by_key[f"te_pa_oname_who_{holder}{letter}"]
                self.assertTrue(trigger.startswith(f"has_variable = te_pa_{holder}_who "), trigger)
                self.assertEqual(sorted(int(x) for x in re.findall(rf"var:te_pa_{holder}_mvn \?= (\d+)", trigger)),
                                 sorted(self.number(m) for m in types))
        self.assertEqual(who[-1], ("", "te_pa_empty"), "the part reads alone where no copy is held")
        reads = {"rc": "te_pa_r_who').GetCulture", "rr": "te_pa_r_who').GetReligion",
                 "lc": "te_pa_l_who').GetCulture", "lr": "te_pa_l_who').GetReligion"}
        for suffix, read in reads.items():
            self.assertIn(f"ScriptContainer.MakeScope.Var('{read}.GetNameNoFormatting", self.loc[f"te_pa_oname_who_{suffix}"])

    def test_the_words(self):
        self.assertEqual(self.loc["te_pa_oname_who_movement_german_national"], '0 "German"')
        self.assertEqual(self.loc["te_pa_oname_who_movement_cossack"], '0 "$movement_cossack_short$"')

    def test_a_notice_reads_the_staged_copy_by_its_type(self):
        cn = texts(entry(self.custom, "te_pa_org_name_cn"))
        for n in self.parts[:5]:
            for letter, types, link in (("c", CULTURE, "GetCulture"), ("r", RELIGION_C, "GetReligion")):
                trigger = dict((k, t) for t, k in cn)[f"te_pa_oname_f{letter}_{n}"]
                self.assertIn(f"var:te_pa_org_name_stage ?= {n} ", trigger)
                self.assertEqual(sorted(int(x) for x in re.findall(r"var:te_pa_org_mvn_stage \?= (\d+)", trigger)),
                                 sorted(self.number(m) for m in types))
                self.assertIn(f"[ROOT.Var('te_pa_l_who').{link}.GetNameNoFormatting]",
                              self.loc[f"te_pa_oname_f{letter}_{n}"])
            for m in NAMED:
                key = gen.org_flat_key(n, plan(), m)
                self.assertIn((f"var:te_pa_org_name_stage ?= {n} var:te_pa_org_mvn_stage ?= {self.number(m)}", key), cn)
                self.assertTrue(self.loc[key].startswith(f'0 "$te_pa_oname_who_{m}$ '))

    def test_a_petition_names_a_peoples_organization_by_its_movement(self):
        pt = texts(entry(self.custom, "te_pa_org_pt_name_cn"))
        keys = [k for _t, k in pt]
        self.assertIn("te_pa_oname_who_pt", keys)
        self.assertFalse([k for k in keys if re.match(r"te_pa_oname_f[cr]_", k)],
                         "a petition's alert lasts; the country's staged copy is a notice's")
        trigger = dict((k, t) for t, k in pt)["te_pa_oname_who_pt"]
        self.assertEqual(sorted(re.findall(r"is_political_movement_type = (\w+)", trigger)), sorted(CULTURE + RELIGION))
        self.assertIn("GetPoliticalMovement.GetNameNoFormatting]'s organization", self.loc["te_pa_oname_who_pt"])

    def test_a_ledger_lines_other_organization_reads_no_copy(self):
        keys = [k for _t, k in texts(entry(self.custom, "te_pa_org_tname_c"))]
        self.assertFalse([k for k in keys if re.match(r"te_pa_oname_f[cr]_", k)])

    def test_nothing_changes_while_no_national_type_is_built(self):
        if any(gen.org_kind(m)[0] == "national" for m in cfg.ORG_BUILT):
            self.skipTest("the National types are built")
        self.assertNotIn("te_pa_org_who_c", gen.render_org_custom_loc(plan()))
        self.assertFalse([k for k in gen.org_loc_entries(plan()) if k.startswith("te_pa_oname_who_")])


class DenyListTest(unittest.TestCase):
    def test_no_national_part_lands_on_a_real_organization(self):
        """§ 12.4, with every culture's and faith's name and every cause's word (the review's fix: change the part,
        never leave a people out); the Faith flavor's parts with every faith's name, its [Who]'s only words."""
        deny = [norm(ln) for ln in text(DENYLIST).splitlines() if ln.strip() and not ln.startswith("#")]
        generic = generic_words()
        words = people_names("culture") | people_names("religion") | {
            rendered(gen.org_who_text(plan(), m)) for m in NAMED}
        faiths = people_names("religion")
        hits = []
        for part in (p for p in cfg.ORG_NAME_PARTS if p.archetype == "national"):
            # the Faith flavor's [Who] is its faith alone (slice E, § 7.5): its parts render with every religion's name
            for word in (faiths if part.flavor == "faith" else words):
                name = f"{word} {part.text}"
                words_of = norm(name)
                hits += [(name, " ".join(d)) for d in deny if denied(words_of, d, generic)]
        self.assertEqual(sorted(set(hits)), [], "a National part lands on a real organization: change the part")

    def test_the_rule_catches_the_cases_it_was_changed_for(self):
        generic = generic_words()
        self.assertTrue(denied(norm("Catholic Rights League"), norm("Catholic League"), generic))
        self.assertTrue(denied(norm("German Association"), norm("German National Association"), generic))


class WidgetTest(unittest.TestCase):
    ARCH = f"EqualTo_CFixedPoint( ScriptContainer.GetVariableValue('te_pa_r_oarch'), " \
           f"'(CFixedPoint){cfg.ORG_ARCHETYPE_N[gen.ORG_NO_ADJ_ARCH]}' )"

    def test_the_row_hover_reads_no_country(self):
        # a hover on an item of the country's list sees the item's own context alone (GUI guide gotcha #24): the
        # row's te_pa_org_row_name_tt read the adjective and drew "The  Labor Assembly", logging 616 lines in a few
        # seconds of hover (2026-12-08, in game). The row takes the page's hover, the name with the article alone.
        gui = pa_gui(ROOT)
        self.assertNotIn("te_pa_org_row_name_tt", gui)
        self.assertNotRegex(text(MISC_LOC), r"(?m)^ te_pa_org_row_name_tt:")
        self.assertRegex(gui, r'tooltip = "te_pa_org_page_name_tt"\s*text = "te_pa_org_row_name"')

    def test_the_page_name_names_its_key_directly(self):
        # the page is an item of the country's list: a key SelectLocalization picks there loses the widget's Country
        # ("New data types does not contain a 'Country' data context"), and te_pa_org_page_name's adjective failed
        # every frame the page was open (2026-12-08, in game); a key the widget's text names reads it (#2249). Since
        # the polish brief of 2026-12-12 the page's header names the organization as the row and the window's list do
        # (te_pa_org_row_name), with one "Movement: X" line under it, and the Organization section no longer repeats it
        gui = pa_gui(ROOT)
        self.assertNotIn("'te_pa_org_page_name' )]", gui)
        self.assertNotIn('text = "te_pa_org_page_name"', gui)
        self.assertNotIn('text = "te_pa_org_page_name_who"', gui)
        head = gui[gui.index("type te_pa_ma_page_header = "):]
        head = head[:head.index("\n\ttype ")]
        self.assertRegex(head, r'tooltip = "te_pa_org_page_name_tt"\s*text = "te_pa_org_row_name"')
        self.assertIn('text = "te_pa_org_page_movement"', head)
        self.assertIn("OpenPoliticalMovementPanel", head)

    def test_the_keys_without_the_adjective(self):
        loc = text(MISC_LOC)
        for key in ("te_pa_org_row_name", "te_pa_org_page_name_tt"):
            value = re.search(rf"^ {key}:0 \"(.*)\"$", loc, re.M).group(1)
            self.assertNotIn("Country", value, key)
            self.assertIn("ScriptContainer.GetCustom('te_pa_org_name_c')", value, key)


class DisplayCopyTest(unittest.TestCase):
    def assert_copies(self, body: str, var: str, scope: str):
        body = re.sub(r"\s+", " ", body)
        self.assertRegex(body, rf"limit = \{{ {re.escape(scope)} = \{{ te_pa_gen_org_people = 1 \}} \}} "
                               rf"set_variable = \{{ name = {var} value = {re.escape(scope)}\.culture \}}")
        self.assertRegex(body, rf"limit = \{{ {re.escape(scope)} = \{{ te_pa_gen_org_people = 2 \}} \}} "
                               rf"set_variable = \{{ name = {var} value = {re.escape(scope)}\.religion \}}")

    def test_the_row_the_ledger_line_and_the_notice_copy_the_movements_own_people(self):
        self.assert_copies(block(ORG_EFFECTS, "te_pa_org_row_copy"), "te_pa_r_who", "scope:te_pa_sync_firm")
        self.assert_copies(block(ORG_EFFECTS, "te_pa_org_ledger_fields"), "te_pa_l_who", "scope:te_pa_l_actor")
        stage = block(PT_EFFECTS, "te_pa_org_ev_stage")
        self.assert_copies(stage, "te_pa_l_who", "scope:$MV$")
        self.assertLess(stage.index("te_pa_drop = { VAR = te_pa_l_who }"), stage.index("name = te_pa_l_who"),
                        "a notice of another organization reads no people left from the last")

    def test_no_script_reads_a_copy(self):
        """pa_identity_audit's a_display holds this for the organizations' script; this, for every file."""
        for path in sorted((ROOT / "common").rglob("*.txt")) + sorted((ROOT / "events").rglob("*.txt")):
            rel = path.relative_to(ROOT).as_posix()
            if rel.startswith("common/customizable_localization/"):
                continue
            for m in re.finditer(r"var:te_pa_[lr]_who\b", path.read_text(encoding="utf-8-sig")):
                self.fail(f"{rel}: {m.group(0)}")


if __name__ == "__main__":
    unittest.main()
