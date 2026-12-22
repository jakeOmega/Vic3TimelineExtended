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


if __name__ == "__main__":
    unittest.main()
