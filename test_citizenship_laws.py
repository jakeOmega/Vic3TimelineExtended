"""The mod's citizenship laws (#627; docs/systems/mod_systems/citizenship.md): Confessional Citizenship judges by faith and
not by culture, Service and Proprietary Citizenship by social class, some group likes each best, and every amendment's ways
in match the laws it can sit on."""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LAW = "law_confessional_citizenship"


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

    def test_the_homeland_line_cancels_the_starting_laws(self):
        """Birthplace counts for nothing under the laws nearly every country has in 1836; retune one, retune this."""
        vanilla = json.loads(_read("vanilla_parsed/common/laws.json"))
        given = int(
            vanilla["law_no_colonial_affairs"][1]["modifier"][1]["country_acceptance_homeland_add"][1]) + _figure(
            _entry("common/laws/extra_laws.txt", "law_local_vernacular"), "homeland")
        self.assertEqual(_figure(self.law, "homeland"), -given)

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

    @staticmethod
    def _stances(ideology):
        block = re.search(r"lawgroup_citizenship = \{(.*?)\}",
                          _entry("common/ideologies/modified.txt", ideology), re.S).group(1)
        return {law: SCALE.index(value) for law, value in re.findall(r"(law_\w+) = (\w+)", block)}

    def test_those_who_rule_by_the_altar_like_it_best(self):
        """A law its backers rate level with another is never asked for (test_migration_laws.py)."""
        for ideology in ("ideology_theocrat", "ideology_carlist", "ideology_miguelist", "ideology_integralist",
                         "ideology_papal_moralist", "ideology_montenegrin_moralist", "ideology_ibadi_imamate"):
            stances = self._stances(ideology)
            self.assertGreater(stances.pop(LAW), max(stances.values()), ideology)

    def test_the_consistency_sweep_never_hands_it_out(self):
        self.assertNotIn(f"activate_law = law_type:{LAW}",
                         _read("common/scripted_effects/extra_law_consistency_generated.txt"))

    def test_the_devout_and_the_old_order_oppose_it(self):
        """The law is meant to be rare (owner, 2026-12-23). These lead or fill most 1836 governments, and any of them on
        "approve" spread it: 220 of 272 countries held it by 1866 in an AI-only game."""
        for ideology in ("ideology_moralist", "ideology_buddhist_moralist", "ideology_hindu_moralist",
                         "ideology_shinto_moralist", "ideology_traditionalist", "ideology_hierarchic",
                         "ideology_japan_hierarchic", "ideology_isolationist", "ideology_reactionary"):
            self.assertLess(self._stances(ideology)[LAW], SCALE.index("neutral"), ideology)


SCALE = ("strongly_disapprove", "disapprove", "neutral", "approve", "strongly_approve")
SERVICE, PROPRIETARY = "law_service_citizenship", "law_proprietary_citizenship"
ARMY = {"te_soldiers_class", "te_officers_class", "te_spacers_class"}
CASTE_ARMY = {"te_soldiers_caste", "te_officers_caste", "te_spacers_class_caste"}


def _limits(body: str) -> dict:
    return {(c, k): int(v) for c, k, v in
            re.findall(r"^\s*country_(\w+)_acceptance_(min|max)_add = (-?\d+)", body, re.M)}


def _classes() -> dict:
    """{hierarchy: {class: its professions}}, over every social class file."""
    out: dict = {}
    for path in sorted((ROOT / "common/social_classes").glob("*.txt")):
        text = re.sub(r"#.*", "", path.read_text(encoding="utf-8-sig"))
        for name, body in re.findall(r"^(\w+) = \{(.*?)^\}", text, re.M | re.S):
            hierarchy = re.search(r"social_hierarchy = (\w+)", body).group(1)
            professions = re.search(r"allowed_professions = \{(.*?)\}", body, re.S).group(1).split()
            out.setdefault(hierarchy, {})[name] = professions
    return out


class SocialClassTests(unittest.TestCase):
    PROFESSIONS = sorted("""academics aristocrats bureaucrats capitalists clergymen clerks engineers farmers laborers
        machinists officers peasants shopkeepers slaves soldiers spacers""".split())

    def test_every_profession_has_one_class_in_each_hierarchy(self):
        """The two files that replace the base game's; the Edo classes are still vanilla's. A pop without a class can crash
        the game."""
        for hierarchy in ("default_social_hierarchy", "british_indian_caste_system"):
            placed = sorted(p for professions in _classes()[hierarchy].values() for p in professions)
            self.assertEqual(placed, self.PROFESSIONS, hierarchy)

    def test_the_caste_laws_treat_soldiers_as_shudras_and_officers_as_kshatriyas(self):
        vanilla = json.loads(_read("vanilla_parsed/common/laws.json"))
        for law in ("law_hindu_caste_enforced", "law_hindu_caste_codified", "law_hindu_caste_not_enforced",
                    "law_affirmative_action"):
            injected = dict(re.findall(r"^\s*country_(\w+) = (\S+)", _entry("common/laws/te_citizenship_laws.txt", law), re.M))
            want = {}
            for key, (_, value) in vanilla[law][1]["modifier"][1].items():
                for old, new in (("shudras", "te_soldiers_caste"), ("kshatriyas", "te_officers_caste")):
                    if key.startswith(f"country_{old}_") and "same_class" not in key:
                        want[key.replace(f"country_{old}", new)] = float(value)
            self.assertEqual({k: float(v) for k, v in injected.items()}, want, law)


class ClassLawTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.service = _entry("common/laws/te_citizenship_laws.txt", SERVICE)
        cls.proprietary = _entry("common/laws/te_citizenship_laws.txt", PROPRIETARY)

    def test_service_is_full_acceptance_for_the_army_and_nobody_else(self):
        for body, army, hierarchy in ((self.service, ARMY, "default_social_hierarchy"),
                                      (_entry("common/static_modifiers/te_citizenship_modifiers.txt", "te_cit_caste_service"),
                                       CASTE_ARMY, "british_indian_caste_system")):
            want = {(c, "min"): 80 for c in army} | {(c, "max"): 79 for c in set(_classes()[hierarchy]) - army}
            if hierarchy != "default_social_hierarchy":
                want[("brahmins", "min")] = -1  # Caste Not Enforced's 80, and a minimum beats a maximum
            self.assertEqual(_limits(body), want)

    def test_proprietary_goes_by_what_a_profession_owns(self):
        army = {("te_officers", "min"): 60, ("te_soldiers", "min"): 60, ("te_soldiers", "max"): 79}
        self.assertEqual(_limits(self.proprietary), {
            ("upper_class", "min"): 80, ("middle_class", "min"): 60, ("lower_class", "max"): 59,
            ("te_spacers_class", "min"): 60, ("te_spacers_class", "max"): 79,
            **{(f"{c}_class", k): v for (c, k), v in army.items()}})
        self.assertEqual(_limits(_entry("common/static_modifiers/te_citizenship_modifiers.txt", "te_cit_caste_proprietary")), {
            ("kshatriyas", "min"): 80, ("brahmins", "min"): 60, ("vaishyas", "min"): 60, ("shudras", "max"): 59,
            ("dalit", "max"): 59, ("te_spacers_class_caste", "min"): 60, ("te_spacers_class_caste", "max"): 79,
            **{(f"{c}_caste", k): v for (c, k), v in army.items()}})

    def test_every_limit_is_registered(self):
        types = _read("common/modifier_type_definitions/te_social_class_modifier_types.txt")
        vanilla = {f"country_{c}_acceptance_{k}_add" for c, k in (
            ("brahmins", "min"), ("kshatriyas", "min"), ("kshatriyas", "max"), ("vaishyas", "min"), ("vaishyas", "max"),
            ("shudras", "max"), ("dalit", "max"))}
        text = "".join(_read(f) for f in ("common/laws/te_citizenship_laws.txt", "common/amendments/extra_amendments.txt",
                                          "common/static_modifiers/te_citizenship_modifiers.txt"))
        for name in set(re.findall(r"country_\w+_acceptance_(?:min|max)_add", text)) - vanilla:
            self.assertRegex(types, rf"(?m)^{name} = \{{")

    def test_barred_both_ways(self):
        castes = {"law_hindu_caste_enforced", "law_hindu_caste_codified", "law_strict_edo_system",
                  "law_intermediate_edo_system", "law_lax_edo_system"}
        for name, body, want in ((SERVICE, self.service, castes),
                                 (PROPRIETARY, self.proprietary, castes | {"law_colonial_slavery"})):
            self.assertEqual(set(re.search(r"disallowing_laws = \{(.*?)\}", body, re.S).group(1).split()), want)
            for other in want:
                self.assertIn(name, _entry("common/laws/te_citizenship_laws.txt", other))

    def test_no_minority_rights_law_keeps_the_army_closed(self):
        for kind in ("violent_hostility", "ghettoization", "discrimination", "cultural_assimilation", "protection",
                     "affirmative_action"):
            body = _entry("common/laws/extra_laws.txt", f"law_minority_rights_{kind}")
            unlocking = re.search(r"unlocking_laws = \{(.*?)\}", body, re.S).group(1)
            for law, text in ((SERVICE, self.service), (PROPRIETARY, self.proprietary)):
                closed = kind in ("violent_hostility", "ghettoization")
                self.assertEqual(law not in unlocking, closed, (kind, law))
                self.assertEqual(f"has_law = law_type:law_minority_rights_{kind}\n" in text, closed, (kind, law))

    def test_someone_likes_each_best(self):
        for law, ideology in ((SERVICE, "ideology_militarist"), (PROPRIETARY, "ideology_plutocratic"),
                              (PROPRIETARY, "ideology_corporate")):
            source = "extra_ideologies" if ideology == "ideology_corporate" else "modified"
            block = re.search(r"lawgroup_citizenship = \{(.*?)\}",
                              _entry(f"common/ideologies/{source}.txt", ideology), re.S).group(1)
            stances = {k: SCALE.index(value) for k, value in re.findall(r"(law_\w+) = (\w+)", block)}
            self.assertGreater(stances.pop(law), max(stances.values()), ideology)


class LimitDisplayTests(unittest.TestCase):
    def test_a_maximum_does_not_read_as_a_bonus(self):
        """Red as vanilla's caste maximums, and no plus sign: 79 is a level, not an addition."""
        types = _read("common/modifier_type_definitions/te_social_class_modifier_types.txt")
        limits = re.findall(r"^country_\w+_acceptance_(max|min)_add = \{\n(.*?)^\}", types, re.S | re.M)
        self.assertGreater(len(limits), 10)
        for kind, body in limits:
            self.assertIn("color = " + {"max": "bad", "min": "good"}[kind], body)
            self.assertIn("difference_sign = no", body)


class AmendmentTests(unittest.TestCase):
    def test_every_way_in_names_the_allowed_laws(self):
        for name, event in (("naturalization_by_residence", 94), ("citizenship_through_service", 95),
                            ("citizenship_by_investment", 96)):
            with self.subTest(amendment=name):
                body = re.sub(r"#.*", "", _entry("common/amendments/extra_amendments.txt", f"amendment_{name}"))
                allowed = set(re.search(r"allowed_laws = \{(.*?)\}", body, re.S).group(1).split())
                petition = _entry("common/scripted_triggers/amendment_petition_triggers.txt", f"te_ap_law_ok_{name}")
                self.assertEqual(set(re.findall(r"has_law = law_type:(\w+)", petition)), allowed)
                debate = _entry("events/extra_law_events.txt", rf"extra_law_events\.{event}")
                self.assertEqual(set(re.findall(r"is_enacting_law = law_type:(\w+)", debate)), allowed)


if __name__ == "__main__":
    unittest.main()
