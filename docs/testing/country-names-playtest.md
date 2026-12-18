# Country names play-test checklist

What the next play-test should look at in the dynamic names of vanilla countries the mod renames
(`common/dynamic_country_names/te_vanilla_country_names.txt`). In-game checks do not gate a merge (CLAUDE.md,
"In-game checks: self-checks and the play-test list"): a PR lands on the offline gate and adds what only the game can
show here. Each PR adds its own section, newest last, and a fixed item is struck through with the commit that fixed it.

## How to run

- **Deploy** per CLAUDE.md, "Play-testing unmerged work" (or from `main`).
- **Where to look.** The country's name in the top bar, the Countries list and the diplomacy panel.
- **Logs.** Read `debug.log`, not `error.log`. Search it for `Duplicated key USA` and `dyn_c_`.
