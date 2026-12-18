# War Wounded play-test checklist

What the next play-test should look at in vanilla's War Wounded journal entry (`je_war_nursing`) as the mod restates it
(`common/journal_entries/te_vanilla_war_nursing.txt`, 2026-11-14): Medevac Helicopters counts as medics when the entry
starts and completes it as Field Hospitals does. In-game checks do not gate a merge (CLAUDE.md, "In-game checks:
self-checks and the play-test list"): a PR lands on the offline gate and adds what only the game can show here. Each PR
adds its own section, newest last, and a fixed item is struck through with the commit that fixed it.

## How to run

- **Deploy** per CLAUDE.md, "Play-testing unmerged work" (or from `main`).
- **A quick case.** Any country with 30 or more battalions. In the console, research `triage`, `modern_nursing` and
  `advanced_military_aircraft` (Medevac Helicopters), and make sure the market sells fabric, liquor, tools and
  aeroplanes (Medevac's `possible`) and opium (Field Hospitals'). Go to war and put a general at a front.
- **Where to look.** The journal's War Wounded entry: its completion conditions while active, the outcome's effects,
  and the Modern Nursing event (`nursing_events.4`) it fires.
- **Logs.** Read `debug.log`, not `error.log`. Search it for `nursing_events`, `complete_nursing_war`,
  `ongoing_war_state` and `je_war_nursing`.
