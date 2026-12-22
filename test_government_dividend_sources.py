"""The mod's sources of government dividend efficiency are a closed list (owner, 2026-12-22, #2815).

Vanilla's base and laws and the mod's laws stack to 100%, 109% with the National Bank. A new source any country can
get must replace one of these or carry a real cost: docs/systems/mod_systems/banking_cycle.md, "Government dividend
efficiency can pass 100%". Change the list here with that decision, not to make the test pass.

Run: python3 -m pytest test_government_dividend_sources.py
"""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MODIFIER = "country_government_dividends_efficiency_add"
SOURCES = {
    "law_command_cooperative_economy": 0.1,
    "law_dirigisme": 0.05,
    "law_state_owned_banking": 0.1,
    "law_state_universal_heir": 0.05,
    "institution_national_bank": 0.01,  # per level
    # Italy only
    "company_eni": 0.05,
    "pm_eni_palazzo": 0.1,
}


def grants():
    found = []
    for path in sorted((ROOT / "common").rglob("*.txt")):
        text = path.read_text(encoding="utf-8-sig")
        if MODIFIER not in text:
            continue
        entity = None
        for raw in text.splitlines():
            line = raw.split("#", 1)[0]
            opened = re.match(r"(?:\w+:)?(\w+)\s*=\s*\{", line)
            if opened:
                entity = opened.group(1)
            for value in re.findall(MODIFIER + r"\s*=\s*(-?[\d.]+)", line):
                found.append((entity, float(value)))
    return found


class Sources(unittest.TestCase):
    def test_no_source_beyond_the_agreed_list(self):
        self.assertEqual(sorted(grants()), sorted(SOURCES.items()))


if __name__ == "__main__":
    unittest.main()
