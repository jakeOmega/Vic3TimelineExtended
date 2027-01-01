"""The AI's fear of nuclear war (te_ai_nuclear_caution_strategies.txt, nuclear_caution_values.txt)."""
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "scripts/analysis"))

import nuclear_caution_model as model  # noqa: E402

STRATEGIES = ROOT / "common/ai_strategies/te_ai_nuclear_caution_strategies.txt"
# Vanilla 1.15.3, game/common/ai_strategies/03_political_strategies.txt: every `type = political`.
AGENDAS = (
    "conservative_agenda", "reactionary_agenda", "progressive_agenda", "egalitarian_agenda", "nationalist_agenda",
    "maintain_mandate_of_heaven", "tanzimat_reforms", "meiji_restoration", "great_reforms",
    "consolidation_agenda", "confrontation_agenda",
)
FIELDS = ("diplomatic_play_support", "diplomatic_play_boldness", "recklessness", "aggression")
# Row -> the least and most agreed with Jake, 2027-01-01.
AGREED = {
    "friend attacked, no pact": (0.01, 0.05),
    "the friend is close to us": (0.10, 0.18),
    "the enemy has under a tenth of our warheads": (0.22, 0.30),
    "the enemy is a pariah": (0.75, 0.85),
    "bloc partner attacked, no pact": (0.70, 0.80),
    "ally attacked": (0.99, 1.0),
    "ally attacked, lukewarm relations": (0.70, 0.80),
    "ally started it": (0.37, 0.47),
    "we have no bomb, no pact": (0.31, 0.41),
}


def strip(path):
    return re.sub(r"#[^\n]*", "", path.read_text(encoding="utf-8-sig"))


def blocks(text, pattern):
    """Top-level name -> body."""
    out = {}
    for m in re.finditer(pattern, text, re.M):
        depth, i = 1, m.end()
        while depth:
            depth += {"{": 1, "}": -1}.get(text[i], 0)
            i += 1
        out[m.group(1)] = text[m.end():i - 1]
    return out


class TestNuclearCaution(unittest.TestCase):
    def setUp(self):
        self.injects = blocks(strip(STRATEGIES), r"^INJECT:ai_strategy_(\w+)\s*=\s*\{")

    def test_every_agenda_carries_the_same_four_fields(self):
        self.assertEqual(sorted(self.injects), sorted(AGENDAS))
        self.assertEqual(len(set(self.injects.values())), 1)
        body = next(iter(self.injects.values()))
        self.assertEqual(sorted(re.findall(r"^\t(\w+) =", body, re.M)), sorted(FIELDS))

    def test_vanilla_agendas_set_none_of_them(self):
        """An INJECT into a script-value field vanilla sets would replace it."""
        try:
            from path_constants import base_game_path
            path = Path(base_game_path) / "game/common/ai_strategies/03_political_strategies.txt"
        except Exception:
            path = None
        if path is None or not path.is_file():
            self.skipTest("no Victoria 3 install")
        vanilla = blocks(strip(path), r"^ai_strategy_(\w+)\s*=\s*\{")
        political = {k: v for k, v in vanilla.items() if re.search(r"\btype\s*=\s*political\b", v)}
        self.assertEqual(sorted(political), sorted(AGENDAS))
        for name, body in political.items():
            for field in FIELDS:
                self.assertNotRegex(body, rf"(?m)^\t{field}\s*=", name)

    def test_pacts_without_a_direction_are_asked_for_the_treatys_countries(self):
        """An alliance or defensive pact asked for its source_country logs an error and reads as absent (seen in game)."""
        text = (ROOT / "common/scripted_triggers/nuclear_caution_triggers.txt").read_text(encoding="utf-8-sig")
        body = text.split("\nnd_wf_protected_by_bomb = {")[1].split("\n}")[0]
        mutual, guarantee = body.split("any_scope_treaty = {")[1:]
        self.assertIn("has_type = defensive_pact", mutual)
        self.assertNotIn("source_country", mutual.split("#")[0])
        for side in ("first_country", "second_country"):
            self.assertIn(f"SIDE = {side}", mutual)
        self.assertIn("te_md_is_guarantee = yes", guarantee)
        self.assertIn("SIDE = source_country", guarantee)

    def test_shares_are_as_agreed(self):
        table = model.table()
        self.assertEqual(sorted(table), sorted(AGREED))
        for name, (low, high) in AGREED.items():
            with self.subTest(case=name):
                self.assertTrue(low <= table[name][1] <= high, table[name])

    def test_everyday_ambitions_stop_and_national_causes_do_not(self):
        s = model.strengths()
        self.assertLessEqual(10 + s["aggression_armed"], 0)
        self.assertGreater(25 + s["aggression_armed"], 0)


if __name__ == "__main__":
    unittest.main()
