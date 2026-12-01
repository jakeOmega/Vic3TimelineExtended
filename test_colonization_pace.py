"""Colonization pace: colonial growth half again vanilla's, and the AI's Colonial Affairs score (2026-12-01).

A Workshop player found the AI colonizing slowly (Africa colonized by 1950), and the owner thinks colonization
too slow (2026-11-01). An AI-only run on main still held 87 decentralized states in 1899. Two changes
(docs/systems/mod_systems/ai.md § AI Institution Scores: Colonial Affairs):

- common/defines/extra_defines.txt: the four colonial growth defines are vanilla's times 1.5;
- common/ai_strategies/edited_default_strategy.txt: Colonial Affairs scores vanilla's 10, +30 while a colony
  grows, and with none growing -10 (as before), -150 once the country has Decolonization. Neocolonialism and
  the Colonial Offices principle keep it at 10, since there it does more than speed colonies.

The AI probe logs colonial growth a colony with four decimals; one printed 0.0 almost everywhere.

Run: python3 -m pytest test_colonization_pace.py -q
"""
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from paradox_file_parser import ParadoxFileParser  # noqa: E402
from vanilla_parsed import vanilla_define  # noqa: E402

DEFINES = ROOT / "common/defines/extra_defines.txt"
STRATEGY = ROOT / "common/ai_strategies/edited_default_strategy.txt"
PROBE = ROOT / "scripts/generators/gen_ai_probe.py"
GROWTH_DEFINES = ("COLONIAL_GROWTH_BASE_FACTOR", "MIN_BASE_COLONIAL_GROWTH", "MAX_BASE_COLONIAL_GROWTH",
                  "MAX_COLONIAL_GROWTH")
SCALE = 1.5


def _strip_comments(text):
    return re.sub(r"#[^\n]*", "", text)


def _mod_define(name):
    found = re.findall(rf"(?m)^\t{name}\s*=\s*([0-9.]+)", _strip_comments(DEFINES.read_text(encoding="utf-8-sig")))
    return [float(v) for v in found]


def _body(value):
    while isinstance(value, (list, tuple)) and len(value) == 2 and value[0] in ("=", "?="):
        value = value[1]
    return value


def _colonial_affairs():
    parser = ParadoxFileParser()
    parser.parse_file(str(STRATEGY), apply_directives=False)
    strategy = _body(parser.data["INJECT:ai_strategy_default"])
    return _body(_body(strategy["institution_scores"])["institution_colonial_affairs"])


def _score(colonizing, decolonization, neocolonialism=False, colonial_offices=False):
    """The block evaluated by hand for one country: its if, else_if and nested if, read from the file."""
    block = _colonial_affairs()
    score = float(_body(block["value"]))
    first, other = _body(block["if"]), _body(block["else_if"])
    if colonizing:
        return score + float(_body(first["add"]))
    if neocolonialism or colonial_offices:
        return score
    score -= float(_body(other["subtract"]))
    if decolonization:
        score -= float(_body(_body(other["if"])["subtract"]))
    return score


class DefinesTest(unittest.TestCase):
    def test_each_growth_define_is_vanillas_times_one_and_a_half(self):
        for name in GROWTH_DEFINES:
            with self.subTest(define=name):
                vanilla = float(vanilla_define("NPops", name))
                self.assertEqual(_mod_define(name), [round(vanilla * SCALE, 10)], "set once, in NPops")

    def test_britain_at_level_one(self):
        """The worked figure in the define's comment: 20M incorporated pops at Colonial Affairs level 1."""
        factor = _mod_define("COLONIAL_GROWTH_BASE_FACTOR")[0]
        growth = 20_000_000 / 1000 * factor * 0.1
        self.assertAlmostEqual(growth, 0.03)
        self.assertGreater(growth, _mod_define("MIN_BASE_COLONIAL_GROWTH")[0])
        self.assertLess(growth, _mod_define("MAX_BASE_COLONIAL_GROWTH")[0])


class ColonialAffairsScoreTest(unittest.TestCase):
    def test_the_scores(self):
        self.assertEqual(_score(colonizing=True, decolonization=False), 40)
        self.assertEqual(_score(colonizing=True, decolonization=True), 40, "a colony still growing is funded")
        self.assertEqual(_score(colonizing=False, decolonization=False), -10, "as before 2026-12-01")
        self.assertEqual(_score(colonizing=False, decolonization=True), -150)
        for exempt in ({"neocolonialism": True}, {"colonial_offices": True}):
            with self.subTest(**exempt):
                self.assertEqual(_score(colonizing=False, decolonization=True, **exempt), 10)

    def test_the_late_term_cancels_the_largest_agenda(self):
        """The political agendas score Colonial Affairs 50 to 150 (vanilla 03_political_strategies.txt); with
        Decolonization and no colony the default's term cancels the largest."""
        self.assertLessEqual(_score(colonizing=False, decolonization=True) + 150, 0)

    def test_the_branches_test_what_the_scores_assume(self):
        block = _colonial_affairs()
        text = STRATEGY.read_text(encoding="utf-8-sig")
        start = text.index("institution_colonial_affairs = {")
        body = _strip_comments(text[start:text.index("institution_social_security", start)])
        self.assertIn("is_under_colonization = yes", body[:body.index("else_if")])
        other = body[body.index("else_if"):]
        self.assertIn("principle_group:principle_group_colonial_offices", other)
        self.assertIn("law_type:law_neocolonialism", other)
        self.assertIn("has_technology_researched = decolonization", other)
        self.assertNotIn("else", _body(block["else_if"]))


class ProbeTest(unittest.TestCase):
    def test_colony_growth_prints_four_decimals(self):
        self.assertRegex(PROBE.read_text(encoding="utf-8"),
                         r'read\("colony_growth", "colonial_growth_per_colony", 4\)')
        effects = (ROOT / "common/scripted_effects/te_ai_probe_effects.txt").read_text(encoding="utf-8-sig")
        self.assertRegex(effects, r"colony_growth=\[THIS\.ScriptValue\('te_aip_colony_growth'\)\|4\]")


if __name__ == "__main__":
    unittest.main()
