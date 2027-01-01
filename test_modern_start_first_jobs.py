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


class FirstJobs(unittest.TestCase):
    def test_people_by_culture_and_by_faith(self):
        tool = load_tool("read_first_jobs")
        save = tool.read(SAVE.splitlines(keepends=True))
        self.assertEqual({("cm_american",): {"job": 100, "peasants": 50, "neither": 5}}, tool.groups(save, "USA"))
        self.assertEqual({("cm_american",): {"laborers": 100, "peasants": 50, "neither": 5}}, tool.groups(save, "USA", professions=True))
        self.assertEqual(
            {("cm_american", "protestant"): {"job": 100}, ("cm_american", "catholic"): {"peasants": 50}}, tool.groups(save, "USA", "GEORGIA")
        )

    def test_a_minority_has_work_nearly_as_often(self):
        tool = load_tool("first_jobs")
        groups = [("german", "", 800_000), ("turkish", "", 120_000), ("polish", "", 80_000)]
        self.assertEqual([800_000, 0, 0], [round(n) for n in tool.hired([n for *_, n in groups], [0, 0, 0], 800_000)])
        want = tool.targets(groups, 0.2)
        self.assertAlmostEqual(800_000, sum(want), delta=1)
        self.assertAlmostEqual(tool.ODDS, (120_000 / want[1] - 1) / (800_000 / want[0] - 1), places=3)
        got = tool.hired([n for *_, n in groups], tool.marks(groups, 0.2), 800_000)
        for a, b in zip(want, got):
            self.assertAlmostEqual(a, b, delta=5_000)

    def test_marks_leave_room_for_the_rest(self):
        tool = load_tool("first_jobs")
        groups = [("a", "", 300_000), ("b", "", 290_000), ("c", "", 280_000), ("d", "", 130_000)]
        for jobless in (0.0, 0.3, 0.6, 0.9, 1.0):
            marked = tool.marks(groups, jobless)
            self.assertLessEqual(sum(marked), tool.HALF * (1 - jobless) * 1_000_000 + 2)

    def test_the_pop_files_are_shared_out(self):
        tool = load_tool("first_jobs")
        jobless = tool.jobless_parts()
        for path in sorted(tool.POPS.glob("*.txt")):
            text = path.read_text(encoding="utf-8-sig")
            self.assertEqual(text, tool.rewritten(text, jobless), f"{path.name}: run companions/modern_start_2026/tools/first_jobs.py")


if __name__ == "__main__":
    unittest.main()
