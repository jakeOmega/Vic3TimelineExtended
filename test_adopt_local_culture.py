"""adopt_local_culture (common/decisions/extra_decisions.txt) swaps a
country's primary cultures for its capital's. The AI takes it as soon as it
can, so a country has to be safe from it while its own people fill it, even
where their culture has no homeland: Israel, Comoros and Nauru lost theirs in
January 2026."""

import unittest
from pathlib import Path

from test_nuclear_deterrence import block, read, strip_comments

DECISIONS = Path(__file__).resolve().parent / "common/decisions/extra_decisions.txt"


class TestAdoptLocalCulture(unittest.TestCase):
    def test_shown_only_where_the_countrys_own_peoples_are_a_minority(self):
        decision = block(strip_comments(read(DECISIONS)), "adopt_local_culture")
        shown = " ".join(block(decision, "is_shown").split())
        self.assertRegex(
            shown,
            r"primary_cultures_percent_country = \{ target_country = ROOT value < 0\.5 \}",
        )
        # Beside the homeland test, not inside its NOT
        self.assertNotIn("primary_cultures_percent_country", block(decision, "NOT"))
        self.assertIn("is_country_alive = yes", shown)


if __name__ == "__main__":
    unittest.main()
