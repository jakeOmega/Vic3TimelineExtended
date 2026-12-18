# Market panel trade additions play-test checklist

What the next play-test should look at in the mod's additions to the Market panel's Trade tab: Exports and Imports by
Value, the Import and Export Partners charts, and the Top Trade Partners table. The All Goods tariff rows have their own
list, `all-goods-tariffs-playtest.md`. In-game checks do not gate a merge (CLAUDE.md, "In-game checks: self-checks and
the play-test list"): a PR lands on the offline gate and adds what only the game can show here. Each PR adds its own
section, newest last, and a fixed item is struck through with the commit that fixed it.

## How to run

- **Deploy** per CLAUDE.md, "Play-testing unmerged work" (or from `main`).
- **Where to look.** Market panel, Trade tab, on your own market and on another market a month into the game (the
  partner lists are built on the monthly pulse).
- **Logs.** Read `debug.log`, not `error.log`.
