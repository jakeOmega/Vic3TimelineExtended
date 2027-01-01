# Laptop game: shared space agencies (PR 3460), one game, about 30 minutes

**ORDER (coordinator, 02:43Z): 1. Before launching, 2. Build, 3. the launch without debug mode (the last section of this file), FIRST; report its result and the commit at once. 4. If it loaded: the game with the steps. If it hung: stop and report, no second launch.**

## Result (run 2027-01-01, commit bc7c944c, the laptop)
Both launches loaded (61 and 59 s of silence after the game-rules line, 48.7 and 50.1 GB at most). Steps 1 to 11 ran and step 12 was skipped.
- The members' parts added up to 1 every month, and the host was repaid what the others paid (51,830 a week of 100,062, later 92,759 of 178,311; self-check ratio 1.00). Nothing and double did what they say.
- A member's program closed as it joined, its progress moved over, and nobody reported a loss. A launch-weather event of France's own program was still pending afterwards; it was left unanswered.
- Suborbital flight, shared 0.473, 0.283 and 0.244, one modifier each. Britain left: France hosted within two days, and had the agency's progress two months later (50.83, then 51.55).
- The page added no error line in half a minute. The button that opens the window wasn't pressed.
- Found and mended: the notice of a milestone named another organization and left out the size of our part. The mended notice hasn't been seen.
- The bill is read once a month, so while a new program hires it lags what the building costs (100,062 against 128,100), and agrees again at the next reading.

## Permission (for --permission and --owner-confirmed-busy)
Jake's standing yes for short laptop checks (2026-12-23 22:43Z) and for the missing graphics reading there (2026-12-24 10:57Z). Conditions: no game open, nobody using the laptop.

## Never
Launch except through `python3 -m game_qa` (read `.claude/skills/game-qa/SKILL.md` first). Deploy, or touch the installed mod folder. Load a save that isn't a copy of ours. Delete `C:\vic3te-data\nuclear_war_save_1957` or anything another thread made. Kill any program but the harness's own game. Resolve a hold: stop and report it. Add a setup to the running game.

## Before launching (any one missing: stop and report the figures)
No game or launcher running; nobody at the laptop; no screen saver up; wall charger, battery 30% or more; Steam running and signed in; 6 GB or more of RAM free and under about 16.5 GB committed after everything is built and WSL is otherwise idle; 5 GB free on C:. While loading: `stop --force` at 53 GB committed.

## Build
In `~/src/Vic3TimelineExtended-qa` (`git status` first; someone's uncommitted work there: use a separate worktree), fetch `claude/project-thread-lb5e63` and check it out detached.
1. `.venv/bin/python scripts/analysis/qa_build_variant.py /mnt/c/vic3te-data/variants/agency`
2. `python3 companions/late_start_1946/tools/build_mod.py /mnt/c/vic3te-data/variants/agency_1946`, the 1946 start of the same commit. The save was made with it.
3. `python3 scripts/analysis/qa_see_through_console.py /mnt/c/vic3te-data/variants/agency_console`
4. `*_1957.4.1.v3` from `C:\vic3te-data\nuclear_war_save_1957` copied into `save games` as `te_qa_copy_agency_19570401.v3`; `cmp` the two.

## Start
`python3 -m game_qa start --permission "..." --as FRA --slow-load 3 --owner-confirmed-busy --unresponsive-s 120 --capture --save te_qa_copy_agency_19570401 --add-mod 'C:\vic3te-data\variants\agency' --add-mod 'C:\vic3te-data\variants\agency_1946' --add-mod 'C:\vic3te-data\variants\agency_console'` and one `--setup NAME=FILE` for each `.txt` file beside this one (twelve). Drop `--capture` if the verb refuses it beside the console folder.
The save came from main 3b318796, which is older than this branch. If it won't load on this build, report it; don't try another save.

## Steps
France is the player's member, Britain the host, Italy the AI member. After every `advance`, read debug.log for `QA `, `TE_ORGANIZATIONS` and `te_io_agency_repaid`, and error.log for `te_io_`, `sr_` and `space_program`. All lines named here are in debug.log.

| # | Do | Right if |
|---|---|---|
| 1 | `who`, `prep`, `advance 35`, `who` | all three have guided missiles; France has a program and `progress suborbital` (or a later milestone) |
| 2 | `found`, `advance 2`, `look`, `who`, `events` | members=3, host Britain; France's program gone; no REPORTED LOST, no event of a lost program for France; France's progress, where it was further along, is now the agency's (`agency progress`, and `account` on France) |
| 3 | `advance 35`, `look` | Britain has a program; bill above 0; `parts add up to 1`; each member's `budget_out` is its `pays` (plus any space costs of its own); Britain's `budget_in` = `repaid` = the other two's `pays` together; the same pays/gdp for France and Italy |
| 4 | `tag GBR`: picture of the Space Program's goods cost and of the budget's Space Race and repayment rows; `tag FRA` | the goods cost a week is `whole=` within about 10% |
| 5 | `pay_nothing`, `advance 2`, `look`; `pay_double`, `advance 2`, `look`; `pay_share` | nothing: France pays 0 with part 0, Italy at most twice what it paid; double: France's pays/gdp is twice Italy's; parts still add up to 1 |
| 6 | `advance 35`, `look` | `TE_SELF_CHECK OK te_io_agency_repaid`, ratio about 1 |
| 7 | `near`, `advance 8`, `events`, `look`, picture of France's notice, `pick 0` | `agency_milestone`; `reward` of the three adds up to 1 and follows the `part` of step 6; each has the milestone's modifier (one of `sr_first_` or `sr_`, never both); France's notice names its part |
| 8 | `advance 35`, then `half`, `advance 35`, `look` | `half` names a milestone; `agency progress` follows it; `account` lines add up to what was gained |
| 9 | `leave`, `advance 2`, `look`, `who` | `agency_host` names France or Italy, the larger economy; it has a program; Britain is no member, and keeps its program and only its own part of the progress |
| 10 | `advance 65`, `look`, `who` | the new host's `progress` is about the `agency progress` of step 9, not 0 |
| 11 | France's Diplomacy panel, Overview, the button at the foot, the agency's page. Picture. `wc -l` of error.log, half a minute with the page open, `wc -l` again | no raw keys, no blanks; not more than a few new lines |
| 12 | only if time is left and the host has reached orbit: `moon`, `carry`, `advance 35`, `look` | `agency_motion code=12 mission=2`; the bill rises |

`near` or `half` says NOTHING ACTIVE: the host's milestone entry hasn't opened. `advance 35` once more and try again; if it still says so, that is a finding.
If time runs short: 2, 3, 6, 7, 9, 10 matter most.

## End
`stop`, always. Report the numbers of each step, every distinct error line that names the files above, the peak of memory, and the pictures, to the thread. Copy debug.log and error.log out of the run folder first. Then remove only what this check made: the three variant folders and `te_qa_copy_agency_19570401.v3`. Tell the coordinator that the laptop is free.

## Added 02:18Z 2027-01-01 (coordinator)
- The 1957 save loaded on the laptop in the war aversion game, peak 49.1 GB of 55.3. A Church game hung while loading at the game-rules line, perhaps with only about 1 GB of RAM free: read free memory right before the launch, and don't launch under 6 GB.
- This thread is the last to use `C:\vic3te-data\nuclear_war_save_1957`. Leave it until this thread has read the report; the thread then decides on deleting it.

## Added 02:20Z (coordinator): the load is a test in itself
This is the first game on main b809fb68; a Church game on a similar main hung while loading, at the game-rules line of debug.log. The same save on main 3b318796 loads in about 7 minutes, with 58 seconds of silence after that line.
- Past the line: report it at once to the thread, with the time and the memory, then go on.
- The log silent there for more than about 8 minutes with memory flat: report it at once, copy the logs, `stop` (`stop --force` if it doesn't answer). DON'T relaunch.

## The launch without debug mode, FIRST of the two launches, about 8 minutes; the merge waits for it
Why: `scripting_best_practices.md`, "A Hang on Load Under the Effect Line". A new file of effects once loaded under the harness's `start` (always debug mode) and hung for a player. This PR adds such a file. Offline the expanded script is 173.3M tokens, far under the 210M limit, which doesn't rule that hang out.
With the variant built and memory checked, in ONE long-lived WSL shell. Afterwards let memory settle and check it again before `start`.
1. `python3 -m game_qa snapshot`, note the id.
2. `python3 -m game_qa launch <id> --permission "..." --owner-confirmed-busy --playset mod_only --add-mod 'C:\vic3te-data\variants\agency' -- -gdpr-compliant -handsoff -run_until=1836.1.4`
   Without `-debug_mode`. It starts a new 1836 game by itself and quits on that date, so nobody has to press Exit to Desktop, which needs Jake's OK. Leave the 1946 folder out.
3. `python3 -m game_qa watch <id>` at once in the same shell: a gap holds the snapshot for good.
4. LOADED: the logs pass the game-rules line (`Duplicated key free_construction`) and lines `Flag '...' is set but is never used` or later follow. HUNG: nothing after that line for 8 minutes with memory flat; then `stop --force`, and report.
5. When the game has ended, `python3 -m game_qa restore <id>`. If it loads but doesn't quit by itself, don't click or kill anything: report it.
Keep the variant folders for the game.

## Added 02:43Z: the laptop is ours
The last game started at 7.2 GB free and 16.3 GB committed, touched 0 free for moments while loading, and peaked at 49.5 of 55.3 GB committed. So up to about 16.5 GB committed before the launch is acceptable. It took about 7 minutes to load.
