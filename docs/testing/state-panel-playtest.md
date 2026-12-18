# State panel play-test checklist

What the next play-test should look at in the state panel: the Overview's tiles and the Local Affairs tab. In-game
checks do not gate a merge (CLAUDE.md, "In-game checks: self-checks and the play-test list"): a PR lands on the offline
gate and adds what only the game can show here. Each PR adds its own section, newest last, and a fixed item is struck
through with the commit that fixed it.

## How to run

- **Deploy** per CLAUDE.md, "Play-testing unmerged work" (or from `main`).
- **Where to look.** Open one of your own states with firms or locals, a Grand Monument, trophies and a regional bloc,
  then a foreign state.
- **Logs.** Read `debug.log`, not `error.log`; a GUI property that fails to parse is logged there.
