"""The committed translations of companions/late_start_1946 keep their markup.

Outdated lines are no failure here, so that the English can change between two
translation passes: `translate_loc.py --companion late_start_1946 --language
<language> outdated` lists those.
"""

import os
import sys
import unittest

REPO = os.path.dirname(os.path.abspath(__file__))
MOD = "late_start_1946"
sys.path.insert(0, os.path.join(REPO, "scripts", "i18n"))
sys.path.insert(0, os.path.join(REPO, "companions", MOD, "tools"))

import loc_context  # noqa: E402
import translate_loc as t  # noqa: E402

LANGUAGES = ("german", "spanish", "russian", "simp_chinese", "japanese", "korean")


class TranslationMemoryTests(unittest.TestCase):
    def test_translations_keep_the_markup_of_their_english(self):
        for language in LANGUAGES:
            with self.subTest(language=language), t.companion(MOD):
                memory = t.load_tm(language)
                self.assertGreater(len(memory), 6000)
                broken = {}
                for key, record in memory.items():
                    errors, _ = t.check_translation(record["en"], record[t.tm_field(language)], language)
                    if errors:
                        broken[key] = errors
                self.assertEqual(broken, {})

    def test_loc_context_names_the_event_an_option_belongs_to(self):
        contexts = loc_context.contexts()
        self.assertIn("Twelve Divisions", contexts["te_ecw_tt_bonn_waits"])


if __name__ == "__main__":
    unittest.main()
