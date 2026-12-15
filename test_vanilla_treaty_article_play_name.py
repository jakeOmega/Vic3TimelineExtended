"""The mod's fix for vanilla's unnamed treaty-article play, and the signal to remove it.

Vanilla names its treaty-article play (dp_default_treaty_article) with
$war_goal_treaty_article_type_name$, a key it never defines, so the play's
notice read "France started a war_goal_treaty_article_type_name Diplomatic
Play against Lucca" when Private Actors pressed a Corporate Concessions demand
(2026-12-15). The mod defines the key in
localization/english/replace/timeline_extended_override_l_english.yml.

Vanilla is read from the committed vanilla_parsed/ snapshot, so after a vanilla
patch (python3 vanilla_parsed.py build) this fails once vanilla defines the key
or names the play otherwise: delete the mod's key and its row in
docs/vanilla/vanilla_known_bugs.md, "Vanilla bugs the mod fixes".

The same file adds the company an enforce goal's article names to the goal's
tooltip subheader; the second test holds that override to vanilla's text.

Run: python3 -m unittest test_vanilla_treaty_article_play_name -v
"""

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VANILLA_LOC = ROOT / "vanilla_parsed/localization_english.json"
OVERRIDE = ROOT / "localization/english/replace/timeline_extended_override_l_english.yml"
MISC = ROOT / "localization/english/te_miscellaneous_l_english.yml"
KNOWN_BUGS = ROOT / "docs/vanilla/vanilla_known_bugs.md"
KEY = "war_goal_treaty_article_type_name"

_LINE = re.compile(r'^\s*([A-Za-z0-9_.\-]+):\d*\s*"(.*)"\s*$')


def loc(path):
    out = {}
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        m = _LINE.match(line)
        if m:
            out[m.group(1)] = m.group(2)
    return out


class TestTreatyArticlePlayName(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.vanilla = json.loads(VANILLA_LOC.read_text(encoding="utf-8"))
        cls.override = loc(OVERRIDE)

    def test_vanilla_still_lacks_the_key(self):
        self.assertEqual(self.vanilla.get("dp_default_treaty_article"), f"${KEY}$",
                         "vanilla names its treaty-article play otherwise now: review the mod's fix")
        self.assertNotIn(KEY, self.vanilla, "vanilla defines the key now: delete the mod's copy and its row")

    def test_the_mod_defines_it(self):
        self.assertTrue(self.override.get(KEY))

    def test_known_bugs_row(self):
        self.assertIn(KEY, KNOWN_BUGS.read_text(encoding="utf-8"))

    def test_subheaders_restate_vanilla(self):
        """The override is vanilla's subheader plus the company line: fail if vanilla changes its own."""
        misc = loc(MISC)
        for key, tail in (
            ("WARGOAL_SUBHEADER_HOLDER_AND_TARGET",
             "[AddLocalizationIf(WarGoal.HoldsArticle, 'TE_WARGOAL_ARTICLE_COMPANY')]"),
            ("WAR_GOAL_DRAFT_SUBHEADER_HOLDER_AND_TARGET",
             "[AddLocalizationIf(WarGoalDraft.HoldsArticle, 'TE_WAR_GOAL_DRAFT_ARTICLE_COMPANY')]"),
        ):
            with self.subTest(key=key):
                self.assertEqual(self.override[key], self.vanilla[key] + tail)
                line_key = tail.split("'")[1]
                self.assertIn(line_key, misc)
                self.assertIn(line_key + "_LINE", misc)
                self.assertIn("GetCompany.GetName", misc[line_key + "_LINE"])


if __name__ == "__main__":
    unittest.main()
