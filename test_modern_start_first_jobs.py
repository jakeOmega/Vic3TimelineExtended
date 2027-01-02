"""The save reader and the sharing out of the first jobs behind the 2026 start's docs/first_jobs.md. No game install needed."""

import unittest

import conftest  # noqa: F401  (stands in for the game's paths)
from test_modern_start_parties import load_tool

SAVE = """SAV01
pops={
	database={
0={
	type=laborers
	workforce=30
	dependents=70
	location=7
	culture=1
	religion=protestant
	workplace=5
	weekly_budget={ 0 0 }
}
1={
	type=peasants
	workforce=10
	dependents=40
	location=7
	culture=1
	religion=catholic
	workplace=6
}
2={
	type=laborers
	workforce=5
	location=8
	culture=1
	religion=catholic
}
	}
}
country_manager={
	database={
3={
	definition="USA"
	budget={
		type=no
	}
states=2
}
	}
}
states={
	database={
7={
	country=3
	region="STATE_GEORGIA"
pops=2
}
8={
	country=3
	region="STATE_OHIO"
}
	}
}
cultures={
	database={
1={
	type=cm_american
}
	}
}
"""

GROUPS = [("german", "", 800_000), ("turkish", "", 120_000), ("polish", "", 80_000)] + [(f"small{i}", "", 20_000 - i) for i in range(6)]
JOBS = {"laborers": 0.4, "clerks": 0.12, "engineers": 0.273, "officers": 0.007}


class FirstJobs(unittest.TestCase):
    def test_people_by_culture_and_by_faith(self):
        tool = load_tool("read_first_jobs")
        save = tool.read(SAVE.splitlines(keepends=True))
        self.assertEqual({("cm_american",): {"job": 100, "peasants": 50, "neither": 5}}, tool.groups(save, "USA"))
        self.assertEqual({("cm_american",): {"laborers": 100, "peasants": 50, "neither": 5}}, tool.groups(save, "USA", professions=True))
        self.assertEqual(
            {("cm_american", "protestant"): {"job": 100}, ("cm_american", "catholic"): {"peasants": 50}}, tool.groups(save, "USA", "GEORGIA")
        )

    def test_a_state_lost_by_february_keeps_its_old_row(self):
        new, old = "state,country,laborers\nAB,B,0.5\nAB_C,A,0.4\n", "state,country,laborers\nAB,A,0.1\nAB,B,0.2\n"
        self.assertEqual("state,country,laborers\nAB,A,0.1\nAB,B,0.5\nAB_C,A,0.4\n", load_tool("first_jobs").with_lost(new, old))

    def test_a_minority_has_work_nearly_as_often(self):
        tool = load_tool("first_jobs")
        want = tool.targets(GROUPS[:3], 0.2)
        self.assertAlmostEqual(800_000, sum(want), delta=1)
        self.assertAlmostEqual(tool.ODDS, (120_000 / want[1] - 1) / (800_000 / want[0] - 1), places=3)

    def test_every_group_gets_the_same_kinds_of_job(self):
        tool = load_tool("first_jobs")
        mixes = tool.professions(GROUPS[:3], JOBS)
        for p in ("laborers", "clerks", "engineers"):
            self.assertAlmostEqual(JOBS[p] * 1_000_000, sum(mix[p] for mix in mixes), delta=2_500)
            self.assertAlmostEqual(mixes[1][p] / sum(mixes[1].values()), mixes[2][p] / sum(mixes[2].values()), places=3)
        self.assertEqual([True, False, False], ["officers" in mix for mix in mixes], "a rare profession goes to the largest group")

    def test_no_town_center_needs_more_than_six_groups(self):
        tool = load_tool("first_jobs")
        mixes, want = tool.professions(GROUPS, JOBS), tool.targets(GROUPS, 1 - sum(JOBS.values()))
        for p in tool.TOWN:
            self.assertLessEqual(sum(p in mix for mix in mixes), tool.MOST)
        for mix, n in zip(mixes, want):
            self.assertAlmostEqual(n, sum(mix.values()), delta=0.01 * n)

    def test_nobody_is_lost(self):
        tool = load_tool("first_jobs")
        for jobs in (JOBS, {"laborers": 1.0}, {"laborers": 0.001}):
            lines = tool.share_out(GROUPS, jobs)
            self.assertEqual(sum(n for *_, n in GROUPS), sum(int(tool.LINE.match(line)[3]) for line in lines))
        self.assertEqual(["\t\t\tcreate_pop = { culture = a religion = x size = 5 }"], tool.share_out([("a", "x", 5)], JOBS))

    def test_the_pop_files_are_shared_out(self):
        tool = load_tool("first_jobs")
        jobs = tool.jobs_by_state()
        for path in sorted(tool.POPS.glob("*.txt")):
            text = path.read_text(encoding="utf-8-sig")
            self.assertEqual(text, tool.rewritten(text, jobs), f"{path.name}: run companions/modern_start_2026/tools/first_jobs.py")


if __name__ == "__main__":
    unittest.main()
