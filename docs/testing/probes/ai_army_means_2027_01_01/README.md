# AI armies within their means: three unattended launches on the laptop

Answers whether the gates and the smaller wish do what `docs/systems/mod_systems/ai.md`, "An AI Army Within Its Means", says. Nobody
plays: each game starts by itself and quits on its date. Read `.claude/skills/game-qa/SKILL.md` first.

**Wait for the coordinator's word before launching.** Jake's word for the 14-month game: 2027-01-01 23:05Z, "I'm fine with that
longer laptop run". The short ones: the standing yes for short laptop checks. Laptop only; no deploy; leave other threads' variant
folders and saves alone; a hold is reported, not resolved.

## Before each launch
No game or launcher running, nobody at the laptop, wall charger, Steam signed in, 6 GB or more of RAM free, under about 16.5 GB
committed, WSL otherwise idle. `stop --force` at 53 GB committed, or if the log is silent for 8 minutes with memory flat; then report.

## Build (in `~/src/Vic3TimelineExtended-qa`, or a worktree if that holds someone's work)
Check out `claude/project-thread-8v8czm` detached.
1. `.venv/bin/python scripts/analysis/qa_build_variant.py /mnt/c/vic3te-data/variants/army_new`
2. The same with `common/combat_unit_types/extra_combat_units.txt` and `common/script_values/zz_te_ai_army_size.txt` checked out from
   the merge base with `main`, into `variants/army_old`; then put the two files back.
3. `companions/late_start_1946/tools/build_mod.py` into `variants/army_1946`, `companions/modern_start_2026/tools/build_mod.py` into
   `variants/army_2026`. If PR 3566 isn't in `main` yet, take the 2026 start from its branch.
4. Copy this folder's `log_folder` to `variants/army_log`.

## Launch
`python3 -m game_qa snapshot`, then `launch <id> --permission "..." --owner-confirmed-busy --playset mod_only --add-mod ... -- -gdpr-compliant
-debug_mode -handsoff -run_until=DATE`, then `watch <id>` at once in the same shell, then `restore <id>` once the game has ended. Copy
`debug.log` and `error.log` out of the run folder before the restore.

| Launch | `--add-mod`, in order | DATE | Time |
|---|---|---|---|
| A | army_old, army_1946, army_log | 1946.2.4 | about 10 minutes |
| B | army_new, army_1946, army_log | 1946.2.4 | about 10 minutes |
| C | army_new, army_2026, army_log | 2027.3.3 | read the pace off the first two months |

`python3 read.py B.log --old A.log` after B. **Go on to C only if** B has no country that lost its army and the world's battalions are
within 5% of A's. Otherwise stop and report.

## Read in C: `python3 read.py C.log PRK YEM SUD MAS QAT KUW SWI`
| Question | Right if |
|---|---|
| Do countries short of money close barracks? | `begins` lines; the named countries' barracks fall toward twice `affordable` or under, and `goods` toward a third of `income`. Without the change: North Korea 225 then 115 after a year, Yemen 19 for five years |
| Does a country at war keep its army? | Ukraine's, Russia's and Sudan's barracks don't fall through this rule (no `begins` while `war=1`) |
| Do old types go? | the share of eras 0 to 2 falls and stays near 0; `ai_conscript_refresh` reads OK, not `stale` |
| Does anyone end with barracks and no army? | the count doesn't grow |
| Script errors | no line of error.log names `te_ai_army`, `te_ai_outgrew` or `extra_combat_units` |

## End
Remove the five `army_*` folders, tell the coordinator the laptop is free, and send the three logs to `/mnt/project-files/ai-army-means/`.
