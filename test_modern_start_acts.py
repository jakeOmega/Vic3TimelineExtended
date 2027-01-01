"""The 2026 start's copies of the main mod's acts on central banks and schools, and the reasons that end them."""
from __future__ import annotations

import re
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent
START = REPO / "companions/modern_start_2026/common"
MAIN = ("extra_amendments.txt", "te_schooling_amendments.txt")
ACTS = {"amendment_cb_inflation_targeting", "amendment_cb_dual_mandate", "amendment_tuition_free_higher_education",
        "amendment_guaranteed_places", "amendment_adult_education"}
REVOKE = re.compile(r"(?:\t#[^\n]*\n)*\tai_will_revoke = \{.*?^\t\}\n", re.M | re.S)


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8-sig")


def bodies(text: str) -> dict[str, str]:
    return dict(re.findall(r"^(?:REPLACE:)?(amendment_\w+) = \{\n(.*?)^\}", text, re.M | re.S))


class ActsTest(unittest.TestCase):
    def setUp(self):
        self.ours = bodies(read(START / "amendments/zz_te_modern_start_acts.txt"))
        self.main = {name: body for file in MAIN for name, body in bodies(read(REPO / "common/amendments" / file)).items()}

    def test_only_the_reason_to_repeal_differs(self):
        """After a change to the main mod's acts, bring the copies up to date and keep the MOD block."""
        self.assertEqual(set(self.ours), ACTS)
        for name, body in self.ours.items():
            with self.subTest(name):
                self.assertEqual(REVOKE.sub("", body), REVOKE.sub("", self.main[name]))
                self.assertEqual(len(REVOKE.findall(body)), 1)

    def test_a_weak_group_or_an_opening_government_repeals_nothing(self):
        for name, body in self.ours.items():
            reason = REVOKE.search(body)[0]
            with self.subTest(name):
                self.assertIn("is_powerful = yes", reason)
                if "_cb_" in name:
                    self.assertIn("law = law_type:law_central_bank_independence", reason)
                else:
                    self.assertIn("NOT = { has_variable = te_modern_start_lived_with_acts }", reason)

    def test_the_opening_marks_who_governs(self):
        text = read(START / "on_actions/zz_te_modern_start_on_actions.txt")
        opening = re.search(r"^te_modern_start_opening = \{\n.*?^\}", text, re.M | re.S)[0]
        self.assertIn("te_modern_start_lived_with_acts = yes", opening)
        self.assertEqual(text.count("te_modern_start_lived_with_acts = yes"), 1)

    def test_no_act_waits_for_a_date(self):
        text = read(START / "scripted_effects/te_modern_start_economy.txt") + read(START / "scripted_effects/te_modern_start_schools.txt")
        for line in text.splitlines():
            if "amendment_cb_" in line and "add_amendment" in line or "amendment_$ACT$" in line:
                self.assertIn("cooldown = 0", line)


if __name__ == "__main__":
    unittest.main()
