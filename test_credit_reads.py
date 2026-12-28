"""Only two values read `credit` bare: it wraps past 2^31 - 1.

The engine hands script a country's debt ceiling as a signed 32-bit number, so a
large economy reads a negative or far too small one (a 2026 start's US, India and
China, 2026-12-25). te_credit_limit floors it at the engine's own minimum; the AI
probe logs the raw figure on purpose. Everything else reads te_credit_limit, or
scaled_debt for a ratio (docs/guides/scripting_best_practices.md).

Run: python3 -m unittest test_credit_reads -v
"""

import json
import re
import unittest
from pathlib import Path

from paradox_file_parser import ParadoxFileParser

ROOT = Path(__file__).resolve().parent
READ = re.compile(r"(?:\b(?:value|add|subtract|multiply|divide|min|max)\s*=\s*(?:[\w:]+\.)*credit\b(?!\s*=))"
                  r"|(?:(?<![\w.:$])credit\s*[<>])")
ALLOWED = {
    "common/script_values/te_ai_probe_values.txt": 1,
    "common/script_values/te_construction_market_ai_values.txt": 1,
}


class CreditReadsTest(unittest.TestCase):
    def test_the_pattern_finds_a_bare_read(self):
        for text in ("divide = credit", "value = root.credit", "limit = { credit > 0 }"):
            self.assertRegex(text, READ)
        for text in ("value = te_credit_limit", "G = credit", "value = scaled_debt"):
            self.assertNotRegex(text, READ)

    def test_nothing_else_reads_credit_bare(self):
        found = {}
        for folder in ("common", "events"):
            for path in (ROOT / folder).rglob("*.txt"):
                text = path.read_text(encoding="utf-8-sig")
                if "credit" not in text:
                    continue
                n = sum(len(READ.findall(line.split("#", 1)[0])) for line in text.splitlines())
                if n:
                    found[str(path.relative_to(ROOT))] = n
        self.assertEqual(found, ALLOWED)

    def test_war_support_reads_the_debt_as_a_ratio(self):
        """Vanilla's two values divide by credit; ours are its steps with scaled_debt."""
        vanilla = json.loads((ROOT / "vanilla_parsed/common/script_values.json").read_text(encoding="utf-8"))
        parser = ParadoxFileParser()
        parser.parse_file(str(ROOT / "common/script_values/zz_te_war_support_debt.txt"), apply_directives=False)
        for name in ("war_support_from_taking_loans", "war_support_from_servicing_debt"):
            with self.subTest(name):
                steps = vanilla[name][1]["if"][1]
                self.assertEqual((steps["add"], steps.pop("divide", None)), (["=", "principal"], ["=", "credit"]),
                                 "vanilla changed this value: review the mod's fix")
                steps["add"] = ["=", "scaled_debt"]
                steps["limit"][1]["scaled_debt"] = steps["limit"][1].pop("credit")
                self.assertEqual(json.loads(json.dumps(parser.data[name]))[1]["if"][1], steps)

    def test_the_floor_is_the_engines(self):
        parser = ParadoxFileParser()
        parser.parse_file(str(ROOT / "common/script_values/te_construction_market_ai_values.txt"), apply_directives=False)
        floor = parser.data["te_credit_limit"][1]["min"][1]
        defines = (ROOT / "vanilla_parsed/defines.json").read_text(encoding="utf-8")
        for key, define in (("add", "COUNTRY_MIN_CREDIT_BASE"), ("multiply", "COUNTRY_MIN_CREDIT_SCALED")):
            value = json.loads(re.search(rf'"{define}": ("[^"]*")', defines).group(1))
            self.assertEqual(float(floor[key][1]), float(value))


if __name__ == "__main__":
    unittest.main()
