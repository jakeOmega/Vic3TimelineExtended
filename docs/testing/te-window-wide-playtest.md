# Timeline Extended window, wide mode: play-test checklist

What the next play-test should look at in the Timeline Extended window's full-screen mode (spec
`docs/superpowers/specs/2026-11-02-te-window-wide-mode-design.md` § 10). In-game checks do not gate a merge
(CLAUDE.md, "In-game checks: self-checks and the play-test list"): a PR lands on the offline gate and adds what only the
game can show here. Each PR adds its own section, newest last, and a fixed item is struck through with the commit that
fixed it.

## How to run

- **Deploy** per CLAUDE.md, "Play-testing unmerged work" (or from `main`).
- **Where to look.** The sidebar button under Map List opens the window. Its "Full Screen" button, at the top right
  above the tabs, switches it to the full-screen frame; "Side Panel", at the top left above the tabs there, switches
  back.
- **Logs.** Read `debug.log`, not `error.log`. Search it for `te_systems_window` and `te_fullscreen_block_window`.

## Read on 2026-12-02 (the Private Actors tab)

Harness run `20261203T014610Z` (a fresh 1836 game, France, this mod only, `main` at `b34591687`;
`docs/testing/game-qa-results-2026-12-02.md`): with Private Actors on, Full Screen draws the frame and the Private
Actors tab's columns. The flash at the window's first opening was not looked for, and no other tab was opened.
