"""The save reader behind the 2026 start's docs/first_jobs.md, on a save of a few lines. No game install needed."""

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
        self.assertEqual(
            {("cm_american", "protestant"): {"job": 100}, ("cm_american", "catholic"): {"peasants": 50}}, tool.groups(save, "USA", "GEORGIA")
        )


if __name__ == "__main__":
    unittest.main()
