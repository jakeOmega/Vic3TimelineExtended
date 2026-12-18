# Grand Monuments: unique dedications, specials and historical opportunities, play-test checklist

What the next play-test should look at for the signatures work (spec
`docs/superpowers/archive/specs/2026-10-16-grand-monument-signatures-design.md` §13). In-game checks do not gate a merge
(CLAUDE.md, "In-game checks: self-checks and the play-test list"): the PR lands on the offline gate and this is what
only the game can show. A fixed item is struck through with the commit that fixed it.

## How to run

- **Deploy** per CLAUDE.md, "Play-testing unmerged work".
- **Start a game in 1836** with the Grand Monuments rule on. China (the Temple of Heaven), Britain (four trophies with
  signatures) and Bavaria (Walhalla's offer) cover most of the list; France has the Arc de Triomphe.
- **Logs.** Read `debug.log`; grep `TE_MONUMENTS: signature` and `TE_MONUMENTS: sig`.
- **Console.** `event te_debug_monuments.8`: (a) hold one of every special, (b) run the landmark and trophy backfill
  now, (c) give the tallest monument the next signature in the table, (d) print every signature's total and every
  monument's signature, parent and whether it counts (1 nationally, 2 locally only, 3 dormant).
