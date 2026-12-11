"""Private Actors, the law pledges' journal entries and their length (docs/systems/mod_systems/private_actors.md
§ Politics at Home, "The pledge's journal entry"; the owner, 2026-12-11: "law pledges for actors to be substantially
longer (I recommend using vanilla as a template), and ... tracking for the pledges via the same mechanism as vanilla
law enactment promises (a journal entry)").

What is pinned here:

- a firm's and an organization's law pledge run five years, vanilla's interest group petition's (je_government_petition,
  1825 days), and the extension is vanilla's three years (negotiation_extension_button, 1095 days) at half the Favor;
- private_actors_config.PLEDGE_JE_SLOTS entries and buttons exist, identical but for the slot's number, each entry
  with a success, a failure and a hidden invalid outcome that read the slot and close it, and no activation triggers
  (so add_journal_entry is its one way in);
- every key the entries' text reads is generated for every slot (a firm's law, an organization's name and Demand);
- one rule for both kinds (te_pa_law_pledge_kept, _broken), and a failed enactment no longer keeps a firm's pledge;
- the pledge's own month marks each kept and broken end, a firm's and an organization's, and the monthly pass runs after both months;
- the extension's marks are dropped with the pledge, and the organization's is a record field (so it waits with a
  disbanded organization's mirror), and its keeping's Favor reads the halving.

Run: .venv/bin/python -m pytest test_private_actors_pledge_je.py -q
"""

import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "scripts" / "generators"))

import private_actors_config as cfg  # noqa: E402

JE = ROOT / "common/journal_entries/je_te_pa_pledges.txt"
BUTTONS = ROOT / "common/scripted_buttons/te_pa_pledge_je_buttons.txt"
EFFECTS = ROOT / "common/scripted_effects/te_pa_pledge_je_effects.txt"
POLITICS = ROOT / "common/scripted_effects/te_pa_politics_effects.txt"
ORG_PT = ROOT / "common/scripted_effects/te_pa_org_pt_effects.txt"
CORE = ROOT / "common/scripted_effects/te_pa_core_effects.txt"
CUSTOM = ROOT / "common/customizable_localization/te_pa_gen_custom_loc.txt"
GEN_LOC = ROOT / "localization/english/te_pa_generated_l_english.yml"


def text(path: Path) -> str:
    return path.read_text(encoding="utf-8-sig")


def block(src: str, name: str) -> str:
    """The body of the top-level `name = { ... }`."""
    m = re.search(rf"^{re.escape(name)} = \{{", src, re.M)
    assert m, name
    depth, i = 0, m.end() - 1
    for j in range(i, len(src)):
        depth += {"{": 1, "}": -1}.get(src[j], 0)
        if depth == 0:
            return src[i + 1:j]
    raise AssertionError(name)


def value(path: str, name: str) -> float:
    m = re.search(rf"^{name} = ([\d.]+)\s*$", text(ROOT / path), re.M)
    assert m, name
    return float(m.group(1))


def strip_comments(src: str) -> str:
    return "\n".join(line.split("#", 1)[0] for line in src.splitlines())


SLOTS = range(1, cfg.PLEDGE_JE_SLOTS + 1)


class LengthTest(unittest.TestCase):
    def test_five_years_as_vanillas_petition(self):
        self.assertEqual(value("common/script_values/te_pa_politics_values.txt", "te_pa_pl_law_months"), 60)
        self.assertIn("te_pa_org_pl_months = { value = te_pa_pl_law_months }",
                      text(ROOT / "common/script_values/te_pa_org_pt_values.txt"))

    def test_the_extension_is_vanillas(self):
        self.assertEqual(value("common/script_values/te_pa_politics_values.txt", "te_pa_pl_ext_months"), 36)
        self.assertEqual(value("common/script_values/te_pa_politics_values.txt", "te_pa_pl_ext_fv_mult"), 0.5)


class RuleTest(unittest.TestCase):
    """One rule for every actor's law pledge (the owner, 2026-12-11), vanilla's petition's: kept once the law is in
    force, broken once the deadline has passed with the law neither in force nor being enacted."""

    TRIGGERS = ROOT / "common/scripted_triggers/te_pa_politics_triggers.txt"

    def test_the_rule(self):
        src = strip_comments(text(self.TRIGGERS))
        self.assertEqual(re.sub(r"\s+", " ", block(src, "te_pa_law_pledge_kept")).strip(), "$IN_FORCE$ = yes")
        broken = re.sub(r"\s+", " ", block(src, "te_pa_law_pledge_broken")).strip()
        self.assertEqual(broken, "has_variable = $UNTIL$ te_history_month_index >= var:$UNTIL$ "
                                 "NOT = { $ENACTING$ = yes }")

    def test_both_kinds_read_it(self):
        firm = block(text(POLITICS), "te_pa_pledge_law_monthly")
        self.assertIn("te_pa_law_pledge_kept = { IN_FORCE = te_pa_pl_firm_law_in_force }", firm)
        self.assertIn("te_pa_law_pledge_broken = { UNTIL = te_pa_pl_until ENACTING = te_pa_pl_firm_law_enacting }",
                      firm)
        org = block(text(ORG_PT), "te_pa_org_pl_month")
        self.assertIn("te_pa_law_pledge_kept = { IN_FORCE = te_pa_org_pl_in_force }", org)
        self.assertIn("te_pa_law_pledge_broken = { UNTIL = te_pa_org_pl_until ENACTING = te_pa_org_pl_enacting }",
                      org)
        # no other deadline test of its own in either month
        self.assertNotIn(">= var:te_pa_pl_until", firm)
        self.assertNotIn("te_pa_org_pl_v_until", org)

    def test_a_failed_enactment_is_not_a_kept_pledge(self):
        firm = block(text(POLITICS), "te_pa_pledge_law_monthly")
        # kept only through the rule's in-force test: the one other end is the broken one
        self.assertEqual(firm.count("te_pa_fv_pledge_kept = yes"), 1)
        self.assertIn("te_pa_drop = { VAR = te_pa_pl_begun }", firm)


class EntryTest(unittest.TestCase):
    def test_one_entry_and_button_a_slot_identical_but_for_the_number(self):
        je, buttons = strip_comments(text(JE)), strip_comments(text(BUTTONS))
        self.assertEqual(re.findall(r"^(je_te_pa_pledge_\d+) = \{", je, re.M),
                         [f"je_te_pa_pledge_{n}" for n in SLOTS])
        self.assertEqual(re.findall(r"^(te_pa_pje_extend_\d+) = \{", buttons, re.M),
                         [f"te_pa_pje_extend_{n}" for n in SLOTS])
        first = block(je, "je_te_pa_pledge_1")
        first_btn = block(buttons, "te_pa_pje_extend_1")
        for n in SLOTS:
            self.assertEqual(re.sub(rf"(_|N = ){n}(?![0-9])", r"\g<1>1", block(je, f"je_te_pa_pledge_{n}")), first, n)
            self.assertEqual(re.sub(rf"(_|N = ){n}(?![0-9])", r"\g<1>1", block(buttons, f"te_pa_pje_extend_{n}")),
                             first_btn, n)

    def test_add_only_with_three_outcomes(self):
        body = block(strip_comments(text(JE)), "je_te_pa_pledge_1")
        self.assertNotIn("is_shown_when_inactive", body)
        self.assertNotIn("possible", body)
        self.assertEqual(body.count("outcome = {"), 3)
        self.assertIn("var:te_pa_pje_end_1 ?= 1", body)
        self.assertIn("var:te_pa_pje_end_1 ?= 2", body)
        self.assertIn("te_pa_pje_lost = { N = 1 }", body)
        self.assertIn("flags = { hidden invalid_outcome }", body)
        self.assertEqual(body.count("te_pa_pje_close = { N = 1 }"), 3)

    def test_the_effects_cover_every_slot(self):
        src = text(EFFECTS)
        for name in ("te_pa_pje_month", "te_pa_pje_take", "te_pa_pje_end"):
            body = block(src, name)
            for n in SLOTS:
                self.assertRegex(body, rf"\b{n}\b", (name, n))
        self.assertIn("add_journal_entry = { type = je_te_pa_pledge_$N$ }", block(src, "te_pa_pje_open"))

    def test_the_lost_test_reads_the_rule(self):
        self.assertIn("te_pa_on = no", block(text(ROOT / "common/scripted_triggers/te_pa_pledge_je_triggers.txt"),
                                             "te_pa_pje_lost"))


class GeneratedKeysTest(unittest.TestCase):
    def test_every_slot_has_its_names(self):
        custom, loc = text(CUSTOM), text(GEN_LOC)
        for n in SLOTS:
            for key in (f"te_pa_pje_law_{n}", f"te_pa_pje_olaw_{n}", f"te_pa_pje_oname_{n}"):
                self.assertRegex(custom, rf"(?m)^{key} = \{{", key)
            self.assertIn(f"var:te_pa_pje_flaw_{n} ?= 1", block(custom, f"te_pa_pje_law_{n}"))
            self.assertIn(f"var:te_pa_pje_olaw_{n} ?= 1", block(custom, f"te_pa_pje_olaw_{n}"))
            self.assertIn(f"var:te_pa_pje_{n} ?= {{", block(custom, f"te_pa_pje_oname_{n}"))
            self.assertIn(f" te_pa_oname_who_pje{n}:0 \"[ROOT.Var('te_pa_pje_{n}')", loc)


class HookTest(unittest.TestCase):
    def test_a_firms_pledge_marks_its_ends(self):
        body = block(text(POLITICS), "te_pa_pledge_law_monthly")
        self.assertEqual(body.count("te_pa_pje_end = { KIND = 1 HOW = 1 }"), 1)
        self.assertEqual(body.count("te_pa_pje_end = { KIND = 1 HOW = 2 }"), 1)
        # marked before the pledge goes, so the end's slot is still found
        self.assertLess(body.index("HOW = 2"), body.index("te_pa_pledge_break = { VERB = 54 }"))
        self.assertIn("te_pa_drop = { VAR = te_pa_pl_ext }", block(text(POLITICS), "te_pa_pledge_drop"))

    def test_an_organizations_pledge_marks_its_ends(self):
        src = text(ORG_PT)
        body = block(src, "te_pa_org_pl_month")
        self.assertEqual(body.count("te_pa_pje_end = { KIND = 2 HOW = 1 }"), 1)
        self.assertEqual(body.count("te_pa_pje_end = { KIND = 2 HOW = 2 }"), 1)
        self.assertIn("BY = te_pa_org_pl_kept_fv_value", body)
        self.assertIn("te_pa_drop = { VAR = te_pa_org_pl_ext }", block(src, "te_pa_org_pl_drop"))
        self.assertIn("te_pa_org_pl_ext", cfg.ORG_RECORD_A2B)

    def test_the_month_runs_after_both_pledges(self):
        body = block(text(CORE), "te_pa_monthly")
        self.assertLess(body.index("te_pa_org_monthly = yes"), body.index("te_pa_pje_month = yes"))
        self.assertLess(body.index("te_pa_politics_monthly = yes"), body.index("te_pa_pje_month = yes"))


if __name__ == "__main__":
    unittest.main()
