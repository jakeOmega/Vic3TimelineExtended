"""The 2026 start's acts on central banks and schools end by the main mod's rule (docs/systems/mod_systems/amendments.md)."""
from __future__ import annotations

import unittest
from pathlib import Path

START = Path(__file__).resolve().parent / "companions/modern_start_2026/common"


class ActsTest(unittest.TestCase):
    def test_the_start_has_no_repeal_rule_of_its_own(self):
        for path in START.glob("amendments/*.txt"):
            self.assertNotIn("ai_will_revoke", path.read_text(encoding="utf-8-sig"), path.name)

    def test_the_opening_acts_keep_five_years(self):
        """Six governments are against their country's free tuition on the first day (docs/later_years.md)."""
        found = 0
        for name in ("te_modern_start_economy.txt", "te_modern_start_schools.txt"):
            for line in (START / "scripted_effects" / name).read_text(encoding="utf-8-sig").splitlines():
                if "add_amendment" in line and ("amendment_cb_" in line or "amendment_$ACT$" in line):
                    self.assertIn("cooldown = 60", line)
                    found += 1
        self.assertEqual(found, 3)


if __name__ == "__main__":
    unittest.main()
