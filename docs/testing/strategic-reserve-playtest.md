# Strategic Reserve panel play-test checklist

What the next play-test should look at in the Strategic Reserve journal entry's panel and the Market panel's Reserve
tab. In-game checks do not gate a merge (CLAUDE.md, "In-game checks: self-checks and the play-test list"): a PR lands
on the offline gate and adds what only the game can show here. Each PR adds its own section, newest last, and a fixed
item is struck through with the commit that fixed it.

## How to run

- **Deploy** per CLAUDE.md, "Play-testing unmerged work" (or from `main`).
- **Where to look.** The journal entry (needs Logistics and a Strategic Reserve Hub; the Establish a Strategic Reserve
  decision builds one), and the Market panel's Reserve tab on your own market.
- **Benches.** A reserve with several goods unlocked, one good full (keep storing until it fills), one on
  an automated policy, and one empty with a negative rate set.
- **Logs.** Read `debug.log`, not `error.log`.
