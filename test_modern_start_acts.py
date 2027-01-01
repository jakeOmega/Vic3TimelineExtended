"""The 2026 start's copies of the main mod's two acts on central banks, and the reason that ends them."""
from __future__ import annotations

import re
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent
START = REPO / "companions/modern_start_2026/common"
MAIN = ("extra_amendments.txt",)
ACTS = {"amendment_cb_inflation_targeting", "amendment_cb_dual_mandate"}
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

    def test_a_bank_act_ends_for_the_banks_independence(self):
        for name, body in self.ours.items():
            reason = REVOKE.search(body)[0]
            with self.subTest(name):
                self.assertIn("is_powerful = yes", reason)
                self.assertIn("law = law_type:law_central_bank_independence", reason)

    def test_only_the_bank_acts_have_no_date(self):
        """Six governments are against their free tuition on the first day, so the school acts keep their five years."""
        found = {"cooldown = 0": 0, "cooldown = 60": 0}
        text = read(START / "scripted_effects/te_modern_start_economy.txt") + read(START / "scripted_effects/te_modern_start_schools.txt")
        for line in text.splitlines():
            if "add_amendment" in line and ("amendment_cb_" in line or "amendment_$ACT$" in line):
                wait = "cooldown = 0" if "amendment_cb_" in line else "cooldown = 60"
                self.assertIn(wait, line)
                found[wait] += 1
        self.assertEqual(found, {"cooldown = 0": 2, "cooldown = 60": 1})


if __name__ == "__main__":
    unittest.main()
