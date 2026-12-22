"""The mod's citizenship laws (#627; docs/systems/mod_systems/citizenship.md): Confessional Citizenship judges by faith and
not by culture, some group likes it best, and the residence amendment's petition matches the laws it can sit on."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LAW = "law_confessional_citizenship"
AMENDMENT = "amendment_naturalization_by_residence"


def _read(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8-sig")


def _entry(rel: str, name: str) -> str:
    return re.search(rf"^(?:\w+:)?{name} = \{{[^\n]*\n(.*?)^\}}", _read(rel), re.M | re.S).group(1)


def _figure(body: str, key: str) -> int:
    return int(re.search(rf"^\s*country_acceptance_{key}_add = (-?\d+)", body, re.M).group(1))


class ConfessionalCitizenshipTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.law = _entry("common/laws/te_citizenship_laws.txt", LAW)

    def test_culture_makes_no_difference_among_foreigners(self):
        language = {_figure(self.law, f"{k}_language_trait{g}") for k, g in
                    (("shared", ""), ("shared", "_group"), ("no_shared", ""))}
        rest = {_figure(self.law, k) for k in (
            "shared_heritage_trait", "shared_heritage_trait_group", "no_shared_heritage_trait",
            "shared_tradition_trait", "no_shared_tradition_trait")}
        self.assertEqual((language, rest), ({40}, {0}))

    def test_faith_outranks_ancestry(self):
        """A foreigner of the state religion stands above a native of any other faith, on the law's own lines."""
        native, foreigner = _figure(self.law, "primary_culture"), _figure(self.law, "no_shared_language_trait")
        faithful = foreigner + _figure(self.law, "state_religion")
        for other in ("shared_religious_trait", "shared_religious_trait_group", "no_shared_religious_trait"):
            self.assertLess(native + _figure(self.law, other), faithful)
        self.assertGreaterEqual(native + _figure(self.law, "state_religion"), 100)

    def test_natives_do_not_wait_for_the_phase_in(self):
        """The engine fades a changed acceptance in over decades, so events take the law's own gap off, both ways."""
        gap = 100 - _figure(self.law, "primary_culture")
        for hook, event in (("on_activate", 1), ("on_deactivate", 2)):
            block = re.search(rf"^\t{hook} = \{{(.*?)^\t\}}", self.law, re.M | re.S).group(1)
            self.assertIn(f"trigger_event = {{ id = te_citizenship.{event} ", block)
            self.assertIn(f"max = {gap}\n", _entry("events/te_citizenship_events.txt", rf"te_citizenship\.{event}"))

    def test_barred_both_ways_with_the_secular_laws(self):
        barred = set(re.search(r"disallowing_laws = \{(.*?)\}", self.law, re.S).group(1).split())
        self.assertEqual(barred, {"law_total_separation", "law_state_atheism"})
        for other in barred:
            self.assertIn(LAW, _entry("common/laws/te_citizenship_laws.txt", other))

    def test_minority_rights_allow_it_except_affirmative_action(self):
        for kind, allowed in (("violent_hostility", True), ("ghettoization", True), ("discrimination", True),
                              ("cultural_assimilation", True), ("protection", True), ("affirmative_action", False)):
            body = _entry("common/laws/extra_laws.txt", f"law_minority_rights_{kind}")
            unlocking = re.search(r"unlocking_laws = \{(.*?)\}", body, re.S).group(1)
            self.assertEqual(LAW in unlocking, allowed, kind)

    def test_the_devout_like_it_best(self):
        """A law its backers rate level with another is never asked for (test_migration_laws.py)."""
        scale = ("strongly_disapprove", "disapprove", "neutral", "approve", "strongly_approve")
        for ideology in ("ideology_moralist", "ideology_papal_moralist", "ideology_buddhist_moralist"):
            block = re.search(r"lawgroup_citizenship = \{(.*?)\}",
                              _entry("common/ideologies/modified.txt", ideology), re.S).group(1)
            stances = {law: scale.index(value) for law, value in re.findall(r"(law_\w+) = (\w+)", block)}
            self.assertGreater(stances.pop(LAW), max(stances.values()), ideology)


class ResidenceAmendmentTests(unittest.TestCase):
    def test_every_way_in_names_the_allowed_laws(self):
        body = _entry("common/amendments/extra_amendments.txt", AMENDMENT)
        allowed = set(re.search(r"allowed_laws = \{(.*?)\}", body, re.S).group(1).split())
        petition = _entry("common/scripted_triggers/amendment_petition_triggers.txt",
                          "te_ap_law_ok_naturalization_by_residence")
        self.assertEqual(set(re.findall(r"has_law = law_type:(\w+)", petition)), allowed)
        debate = _entry("events/extra_law_events.txt", r"extra_law_events\.93")
        self.assertEqual(set(re.findall(r"is_enacting_law = law_type:(\w+)", debate)), allowed)


if __name__ == "__main__":
    unittest.main()
