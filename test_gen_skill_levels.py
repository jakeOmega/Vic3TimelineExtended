"""The production methods' and technologies' rises in the census's skill levels (scripts/generators/gen_skill_levels.py)."""
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "scripts" / "generators"))
import gen_skill_levels as gen  # noqa: E402

RISING = {"academics", "bureaucrats", "clerks", "machinists", "officers", "shopkeepers"}


class TestSkillLevels(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.state = gen.load_state(ROOT)

    def test_committed_files_are_current(self):
        stale = gen.regenerate(self.state, dry_run=True)["changed_files"]
        self.assertEqual(stale, [], "run .venv/bin/python scripts/generators/gen_skill_levels.py")

    def test_only_the_agreed_professions_rise(self):
        self.assertEqual({p for rises in gen.RISES.values() for p in rises}, RISING)
        self.assertLessEqual(max(r for rises in gen.RISES.values() for r in rises.values()), 3)

    def test_a_rise_is_jobs_times_the_share(self):
        """A University's Analytical Philosophy Department: 100 academics of its own and 500 of its secular academia."""
        self.assertEqual(float(gen.amounts(self.state)["pm_analytical_philosophy_department"]["academics"]), 600 * 0.60)

    def test_a_barracks_battalion_counts_its_officers(self):
        self.assertEqual(gen.Jobs(self.state).own("pm_officer_academies", "officers"), 300)

    def test_a_later_method_in_a_group_never_asks_less(self):
        """Within a method group a profession's rise only grows, side choices aside."""
        groups = self.state.mod_parsers["PM Groups"].data
        for name, body in groups.items():
            for p in RISING:
                rises = [gen.RISES[m][p] for m in gen.unwrap(gen.unwrap(body).get("production_methods", []))
                         if p in gen.RISES.get(m, {}) and m != "pm_reserve_cadre" and "headquarter" not in m]
                self.assertEqual(rises, sorted(rises), (name, p))

    def test_technologies(self):
        found = {}
        for path in (ROOT / "common" / "technology" / "technologies").glob("*.txt"):
            text = path.read_text(encoding="utf-8-sig")
            for block in re.finditer(r"(?ms)^(?:INJECT:)?(\w+) = \{.*?^\}", text):
                for p, v in re.findall(r"state_skill_level_(\w+)_mult = ([\d.]+)", block[0]):
                    found[block[1], p] = float(v)
        self.assertEqual(found, {
            ("computing_machines", "academics"): .1, ("knowledge_economy", "academics"): .1,
            ("generative_ai", "academics"): .1, ("identification_documents", "bureaucrats"): .1,
            ("mass_surveillance", "bureaucrats"): .1, ("cybersecurity", "bureaucrats"): .1,
            ("network_centric_warfare", "officers"): .1, ("jadc2", "officers"): .1, ("knowledge_economy", "clerks"): .05})


if __name__ == "__main__":
    unittest.main()
