"""Private Actors, what a Corporate Concessions article does for the concessions of the firm it names
(docs/superpowers/specs/2026-12-13-pa-pledges-abroad-design.md § 6; the owner, 2026-12-13: "That treaty article could
also block expulsion or a local firm driving it out", and of rivals, "Perhaps also wear it down less per attempt?").

What is pinned here:

- the article is read through one trigger, te_pa_cn_cc_held: granted by the host itself, or, for a subject host, by its
  top overlord (as investment rights are read, te_pa_cn_rights_held), and legal basis 4 reads it;
- a slot is protected (te_pa_cn_protected) by that article or by its host being its home's subject;
- a protected concession is never weighed by an AI host for expulsion, its Expel button says why it is invalid, and an
  expulsion declared before the article came into force ends at the host's next month (ledger 132);
- a rival takes half the strength from a protected concession and never takes its last point, so no drive-out closes it;
- a protected concession's firm never petitions for protection.

Run: .venv/bin/python -m pytest test_private_actors_cc_protect.py -q
"""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ABROAD_TRIGGERS = ROOT / "common/scripted_triggers/te_pa_abroad_triggers.txt"
ABROAD_EFFECTS = ROOT / "common/scripted_effects/te_pa_abroad_effects.txt"
ABROAD_VALUES = ROOT / "common/script_values/te_pa_abroad_values.txt"
PROTECT_TRIGGERS = ROOT / "common/scripted_triggers/te_pa_protect_triggers.txt"
MISC_LOC = ROOT / "localization/english/te_miscellaneous_l_english.yml"
CONCEPTS_LOC = ROOT / "localization/english/te_concepts_l_english.yml"


def text(path: Path) -> str:
    return path.read_text(encoding="utf-8-sig")


def strip_comments(src: str) -> str:
    return re.sub(r"#[^\n]*", "", src)


def block(src: str, name: str) -> str:
    """The body of the top-level `name = { ... }`, comments removed."""
    m = re.search(rf"^{re.escape(name)} = \{{", src, re.M)
    assert m, name
    depth, i = 0, m.end() - 1
    for j in range(i, len(src)):
        depth += {"{": 1, "}": -1}.get(src[j], 0)
        if depth == 0:
            return strip_comments(src[i + 1:j])
    raise AssertionError(name)


def squash(body: str) -> str:
    return re.sub(r"\s+", " ", body)


class GrantorTest(unittest.TestCase):
    def test_basis_4_reads_the_grantor(self):
        src = text(ABROAD_TRIGGERS)
        self.assertIn(
            "te_pa_cn_cc_held = { HOST = scope:te_pa_cn_bhost HOME = scope:te_pa_home FIRM = scope:te_pa_cn_firm }",
            squash(block(src, "te_pa_cn_b_cc")))
        held = squash(block(src, "te_pa_cn_cc_held"))
        self.assertIn("te_pa_cn_cc_own = { HOST = $HOST$ HOME = $HOME$ FIRM = $FIRM$ }", held)
        self.assertIn("te_pa_cn_cc_via_overlord = { HOST = $HOST$ HOME = $HOME$ FIRM = $FIRM$ }", held)
        own = squash(block(src, "te_pa_cn_cc_own"))
        for want in ("has_type = corporate_concessions", "source_country = $HOST$", "target_country = $HOME$",
                     "input_company ?= $FIRM$"):
            self.assertIn(want, own)
        over = squash(block(src, "te_pa_cn_cc_via_overlord"))
        for want in ("is_subject = yes", "top_overlord ?=", "NOT = { this = $HOME$ }",
                     "has_type = corporate_concessions", "source_country = $HOST$.top_overlord",
                     "input_company ?= $FIRM$"):
            self.assertIn(want, over)

    def test_protected_reads_both_forms(self):
        body = squash(block(text(ABROAD_TRIGGERS), "te_pa_cn_protected"))
        self.assertIn("te_pa_cn_cc_held = { HOST = scope:te_pa_cnp_host HOME = scope:te_pa_cnp_home "
                      "FIRM = scope:te_pa_cnp_firm }", body)
        self.assertIn("is_subject_of = scope:te_pa_cnp_home", body)
        # the firm's scope is saved inside the read of its variable, so a slot with none never reads another's
        self.assertRegex(body, r"var:te_pa_c\$N\$_firm \?= \{ save_temporary_scope_as = te_pa_cnp_firm te_pa_cn_cc_held")


class ExpulsionTest(unittest.TestCase):
    def test_an_ai_host_never_weighs_a_protected_concession(self):
        body = block(text(ABROAD_EFFECTS), "te_pa_ex_weigh")
        limit = body[:body.index("te_pa_ex_lean_load")]
        self.assertIn("NOT = { te_pa_cn_protected = { N = $N$ } }", squash(limit))

    def test_the_expel_button_names_the_treaty(self):
        body = squash(block(text(ABROAD_TRIGGERS), "te_pa_ab_can_expel_row"))
        self.assertIn("custom_tooltip = { text = te_pa_ab_expel_treaty_tt", body)
        tail = body[body.index("text = te_pa_ab_expel_treaty_tt"):]  # the last tooltip: to the trigger's end
        for n in ("1", "2"):
            self.assertIn(f"var:te_pa_ab_n ?= {n} var:te_pa_ab_state ?= {{ NOT = {{ te_pa_cn_protected = {{ N = {n} }} }} }}",
                          tail)

    def test_a_declared_expulsion_ends_once_protected(self):
        src = text(ROOT / "common/scripted_effects/te_pa_core_effects.txt")
        body = squash(block(src, "te_pa_monthly"))
        self.assertIn("te_pa_ex_protected = yes", body)
        self.assertLess(body.index("te_pa_ex_protected = yes"), body.index("change_variable = { name = te_pa_ex_months"))
        branch = body[body.index("te_pa_ex_protected = yes"):body.index("change_variable = { name = te_pa_ex_months")]
        self.assertIn("VERB = 132", branch)
        self.assertIn("te_pa_ex_clear = yes", branch)
        trig = squash(block(text(ABROAD_TRIGGERS), "te_pa_ex_protected"))
        for n in ("1", "2"):
            self.assertIn(f"var:te_pa_ex_n ?= {n} var:te_pa_ex_state ?= {{ te_pa_cn_protected = {{ N = {n} }} }}", trig)


class RivalTest(unittest.TestCase):
    def test_a_rival_takes_half_and_never_closes_it(self):
        src = text(ABROAD_VALUES)
        m = re.search(r"^te_pa_cn_take_protected_mult = ([\d.]+)", src, re.M)
        self.assertTrue(m)
        self.assertEqual(float(m.group(1)), 0.5)
        for n in ("1", "2"):
            body = squash(block(src, f"te_pa_cn_str_minus_take_{n}"))
            m = re.search(rf"if = \{{ limit = \{{ te_pa_cn_protected = \{{ N = {n} }} }} (.*?) }} else", body)
            self.assertTrue(m, n)
            self.assertIn("multiply = te_pa_cn_take_protected_mult", m.group(1))
            self.assertIn("min = 1", m.group(1))


class PetitionTest(unittest.TestCase):
    def test_a_protected_concession_never_asks(self):
        self.assertIn("NOT = { te_pa_cn_protected = { N = $N$ } }",
                      squash(block(text(PROTECT_TRIGGERS), "te_pa_pr_slot_asks")))


class TextTest(unittest.TestCase):
    def test_the_new_keys_have_text(self):
        self.assertTrue(re.search(r"(?m)^ te_pa_ab_expel_treaty_tt:0 \"", text(MISC_LOC)))
        m = re.search(r"(?m)^ corporate_concessions_effects_desc:0 \"(.*)\"$", text(CONCEPTS_LOC))
        self.assertTrue(m)
        self.assertIn("cannot expel", m.group(1))


if __name__ == "__main__":
    unittest.main()
