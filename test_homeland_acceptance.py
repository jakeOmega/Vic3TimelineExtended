"""Homeland acceptance points by law (owner, 2026-12-22; pops_and_migration.md, "Homeland Acceptance")."""

import glob
import os
import unittest

from paradox_file_parser import ParadoxFileParser

ROOT = os.path.dirname(os.path.abspath(__file__))
KEY = "country_acceptance_homeland_add"

EXPECTED = {
    "law_subjecthood": 30,
    "law_official_nationality": 30,
    "law_multilingual_federalism": 15,
    "law_local_vernacular": 0,
    "law_civic_monolingualism": -5,
    "law_linguistic_purity": -5,
    "law_state_led_language_reform": -5,
    "law_ubiquitous_translation": -5,
    "law_confessional_citizenship": -10,  # cancels No Colonial Affairs (test_citizenship_laws.py)
}


def _homeland_points():
    points = {}
    for path in sorted(glob.glob(os.path.join(ROOT, "common", "laws", "*.txt"))):
        parser = ParadoxFileParser()
        parser.parse_file(path, apply_directives=False)
        for name, (_, law) in parser.data.items():
            _, modifier = law.get("modifier", ("=", {}))
            if KEY in modifier:
                points[name.split(":")[-1]] = float(modifier[KEY][1])
    return points


class HomelandAcceptanceTest(unittest.TestCase):
    def test_homeland_points_by_law(self):
        self.assertEqual(_homeland_points(), EXPECTED)


NOT_HOME = "country_acceptance_not_homeland_add"
# The Colonial Empire's own modifiers keep the line for pops away from home alone.
COLONIAL = {"imperial_federation_modifier", "mandate_system_modifier", "colonial_empire_stable_modifier",
            "commonwealth_path_modifier", "quiet_assimilation_path_modifier", "colonial_empire_solidified_modifier",
            "colonial_integration_progress_modifier"}


class CivilRightsReachNativesTest(unittest.TestCase):
    """The civil rights movement's gains and losses reach peoples at home at the same figure (owner, 2026-12-23)."""

    def test_both_lines_match(self):
        parser = ParadoxFileParser()
        parser.parse_file(os.path.join(ROOT, "common", "static_modifiers", "extra_modifiers.txt"), apply_directives=False)
        seen = 0
        for name, (_, body) in parser.data.items():
            if NOT_HOME not in body:
                continue
            if name in COLONIAL:
                self.assertNotIn(KEY, body, name)
            else:
                self.assertEqual(body.get(KEY, (None, None))[1], body[NOT_HOME][1], name)
                seen += 1
        self.assertEqual(seen, 20)


if __name__ == "__main__":
    unittest.main()
