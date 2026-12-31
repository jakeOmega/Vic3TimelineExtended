"""The twelve regional unions share their world conditions, and no lone giant walks through them.

The AI's United States absorbed Mexico and Central America as soon as it had Decolonization (owner, 2026-12-24):
its own states were 50 of the 60 needed, and the alignment and rivalry tests counted major powers only, so with no
other in the region they had nobody to check.
"""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
UNIONS = {"AFU", "EUN", "UNA", "INM", "EAF", "DAR", "SAM", "SEU", "LTU", "WAF", "EAU", "ATU"}
CONDITIONS = ("te_union_external_pressure", "te_union_bloc_aligned", "te_union_no_internal_rivalry")
CANADA_AND_CARIBBEAN = {f"STATE_{name}" for name in (
    "NORTHWEST_TERRITORIES NUNAVUT ONTARIO QUEBEC NEWFOUNDLAND MANITOBA ALBERTA SASKATCHEWAN NEW_BRUNSWICK "
    "YUKON_TERRITORY BRITISH_COLUMBIA WESTERN_CUBA CENTRAL_CUBA EASTERN_CUBA JAMAICA HAITI SANTO_DOMINGO "
    "WEST_INDIES BAHAMAS PUERTO_RICO BERMUDA").split()}


def read(path):
    return re.sub(r"#.*", "", (ROOT / path).read_text(encoding="utf-8-sig"))


def block(text, name, indent=""):
    match = re.search(rf"^{indent}{name} = \{{\n(.*?)^{indent}\}}", text, re.S | re.M)
    assert match, name
    return match[1]


class RegionalUnionGates(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.formations = read("common/country_formation/te_formable_countries.txt")
        cls.plays = read("common/diplomatic_plays/te_unification_plays.txt")
        cls.triggers = read("common/scripted_triggers/formable_gating_triggers.txt")

    def test_every_union_asks_the_same_of_its_own_region(self):
        for tag in sorted(UNIONS):
            with self.subTest(tag=tag):
                body = block(self.formations, tag)
                region = re.search(r"^\tgeographic_region = geographic_region_(\w+)", body, re.M)[1]
                possible, ai = block(body, "possible", "\t"), block(body, "ai_will_do", "\t")
                for condition in CONDITIONS:
                    self.assertIn(f"{condition} = {{ REGION = {region} }}", possible)
                    self.assertIn(f"{condition} = {{ REGION = {region} }}", ai)
                outranked = f"te_union_ai_outranked = {{ REGION = {region} }}"
                self.assertIn(outranked, ai)
                partners = f"te_union_ai_long_partners = {{ REGION = {region} }}"
                self.assertIn(partners, ai)
                self.assertNotIn("te_union_ai", possible, "players aren't held to it")
                self.assertIn(f"te_is_major_union_power = {{ REGION = {region} }}", body)
                play = block(self.plays, re.search(r"unification_play = (\w+)", body)[1])
                self.assertRegex(play, r"\n\t\t" + re.escape(f"te_union_bloc_aligned = {{ REGION = {region} }}"),
                                 "a play asks everyone for long partners")
                self.assertRegex(play, r"limit = \{ is_ai = yes \}\s+" + re.escape(outranked) + r"\s+" + re.escape(partners))

    def test_no_other_formation_uses_the_union_conditions(self):
        users = {tag for tag, body in re.findall(r"^(\w{3}) = \{\n(.*?)^\}", self.formations, re.S | re.M)
                 if "te_union_" in body}
        self.assertEqual(users, UNIONS)

    def test_minor_powers_count(self):
        constituent = block(self.triggers, "te_is_union_constituent")
        self.assertIn("country_rank >= rank_value:minor_power", constituent)
        for name in ("te_union_bloc_aligned", "te_union_no_internal_rivalry"):
            self.assertIn("te_is_union_constituent", block(self.triggers, name))

    def test_a_treaty_makes_no_long_partner(self):
        """NATO's treaties let the owner's United States of 2026 found the Atlantic Union and annex eight allies (2026-12-31)."""
        aligned = block(self.triggers, "te_union_bloc_aligned")
        self.assertIn("te_union_long_partner = yes", aligned)
        self.assertIn("count = all", aligned)
        self.assertNotIn("is_aligned_with_root", aligned)
        partner = block(self.triggers, "te_union_long_partner")
        self.assertEqual(re.findall(r"^\t\t(\w+) = ", partner, re.M), ["is_subject_of", "AND", "te_io_unites_long_with"])
        self.assertEqual(partner.count("tenure_in_current_power_bloc_years >= 10"), 2, "the partner and the founder")
        organization = block(read("common/scripted_triggers/te_io_triggers.txt"), "te_io_unites_long_with")
        for purpose in ("trd", "con"):
            self.assertRegex(organization, rf"var:te_io_o_{purpose} \?= \{{\s+var:te_io_u_11 \?= 3\s+te_io_age >= 10\s+"
                                           r"is_target_in_variable_list = \{ name = te_io_m target = \$TARGET\$ \}")

    def test_the_ai_waits_for_a_bloc_that_has_lasted(self):
        """The United States and France merged five months after founding NATO in a 1946 start (2026-12-24)."""
        partners = block(self.triggers, "te_union_ai_long_partners")
        self.assertEqual(partners.count("tenure_in_current_power_bloc_years >= 10"), 2, "the candidate and its partners")
        self.assertIn("current_cohesion_percentage >= 0.75", partners)
        self.assertIn("te_is_union_constituent", partners)

    def test_the_united_states_mexico_and_central_america_are_not_enough(self):
        regions = read("common/geographic_regions/te_formable_regions_generated.txt")
        states = set(re.findall(r"STATE_\w+", block(regions, "geographic_region_united_north_america")))
        self.assertLessEqual(CANADA_AND_CARIBBEAN, states)
        share = float(re.search(r"required_states_fraction = ([\d.]+)", block(self.formations, "UNA"))[1])
        self.assertGreater(share * len(states), len(states - CANADA_AND_CARIBBEAN))


if __name__ == "__main__":
    unittest.main()
