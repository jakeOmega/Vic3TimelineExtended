# Tourism play-test checklist

What the next play-test should look at in the tourism card. In-game checks do not gate a merge (CLAUDE.md, "In-game
checks: self-checks and the play-test list"): a PR lands on the offline gate and adds what only the game can show here.
Each PR adds its own section, newest last, and a fixed item is struck through with the commit that fixed it.

## How to run

- **Deploy** per CLAUDE.md, "Play-testing unmerged work" (or from `main`).
- **Where to look.** Open a state's panel; the tourism card sits above the status grid. Its Throughput column lists the
  sources, and the footer's "All modifiers" line shows what the engine applied (up to a month behind the sources).
- **Logs.** Read `debug.log`, not `error.log`.

## Harness run, 2026-11-11 (1.15.1)

Run through `python3 -m game_qa` on a fresh 1836 game; figures and run folders in `docs/testing/game-qa-results-2026-11-11.md`.

Agra OK: the Taj Mahal's state reads +0.4 from `tourism_bonus_from_monuments`, so `is_building_type` matches inside `every_scope_building`.
