"""The migration laws restrict in a fixed ladder (owner, 2026-12-22): a law that sets no threshold is open borders."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def _law(rel: str, name: str) -> str:
    text = (ROOT / rel).read_text(encoding="utf-8-sig")
    return re.search(rf"^(?:\w+:)?{name} = \{{\n(.*?)^\}}", text, re.M | re.S).group(1)


def _sum(body: str, prefix: str) -> int:
    return sum(int(v) for v in re.findall(rf"^\s*{prefix}_add = (-?\d+)", body, re.M))


class MigrationLawTests(unittest.TestCase):
    def test_the_two_laws_bar_strangers_in_steps(self):
        new = "common/laws/te_migration_laws.txt"
        guest, selective = (_sum(_law(new, law), "country_migration_restrictiveness")
                            for law in ("law_guest_workers", "law_selective_immigration"))
        # the acceptance of a culture that shares no language, heritage or tradition
        supremacy, exclusion, multicultural = (
            _sum(_law("common/laws/modified.txt", law), r"country_acceptance_no_shared_\w+")
            for law in ("law_national_supremacy", "law_cultural_exclusion", "law_multicultural"))
        # a pop at the threshold may move; one below it may not
        self.assertLess(supremacy, guest)
        self.assertLessEqual(guest, exclusion)
        self.assertLess(exclusion, selective)
        self.assertLess(selective, multicultural)


if __name__ == "__main__":
    unittest.main()
