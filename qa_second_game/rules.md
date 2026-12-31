# Laptop check: Leagues, the Red Cross and the new organization rules, in one game

You are on EvelynTheLaptop. This is a NEW check; the Church one is finished. Goal: see whether the three new pieces work in a game started in 1836 and what their pages look like. SHORT: ONE game, about 60 minutes in all at most. Everything is in one test commit: branch `claude/project-thread-gsh191`, 1cab12f0.

## Permission (quote for --permission and --owner-confirmed-busy)
Jake, standing yes for short laptop checks, 2026-12-23 22:43Z, and 2026-12-24 10:57Z "Yes, for all short laptop checks" for the missing graphics load reading. Conditions: no game open, nobody using the laptop.

## Never
- Launch or drive the game except through `python3 -m game_qa` (read `.claude/skills/game-qa/SKILL.md` first).
- Deploy, touch the installed mod folder or the user-data folder, load one of Jake's own saves, commit, push, change repo files, or delete files you did not make in this check. Modern Day's thread may still be reading saves and run folders there: leave its files alone.
- Kill any program but the harness's own game (`stop --force`). If the harness reports a hold, stop and report it.
- Press or kill the screen saver. If the OLED Care screen saver, a lock screen or a prompt is up, stop and report.

## Before launching: all must be true, otherwise stop and report the figures
1. No victoria3.exe or launcher running; nobody using the laptop (idle time).
2. On wall power, battery 30% or more. Steam running and signed in (don't start it).
3. FREE SPACE ON C: at least 5 GB, both before you build and just before the launch. Under that, stop.
4. After the variant is built and nothing else runs in WSL: 6 GB or more of RAM free; commit limit about 55 GB with at most about 17 GB in use. The last run peaked at 47.4 GB from 13.4.

## Prepare
Confirm the installed mod is 1.9.0 (main a96b08b2). In WSL, `~/src/Vic3TimelineExtended-qa`: check `git status`; if it holds someone's uncommitted work, use a separate worktree. Fetch the branch with `--depth=1`, check it out detached (1cab12f0). Build with `scripts/analysis/qa_build_variant.py` into a NEW folder `C:\vic3te-data\variants\orgs-three`; about 85 to 130 files, nothing big in gfx (report first if it is over 30 MB). See-through console: `qa_see_through_console.py` into `orgs-three-console`, or reuse `church-on-190-console` (same installed version).

Setups in a new folder `C:\vic3te-data\orgs_check_2026_12_31\setups`, all given at `start` (bodies run in the played country's scope):

`tech.txt`
```
add_technology_researched = railways
add_technology_researched = modern_nursing
```
`pledge.txt`
```
save_scope_as = te_pa_home
random_company = {
	limit = { has_variable = te_pa_init }
	set_variable = { name = te_pa_pl_kind value = 1 }
	set_variable = { name = te_pa_pl_law value = 14 }
	set_variable = { name = te_pa_pl_until value = te_pa_pl_until_law_value }
	save_scope_as = te_pa_pje_who
}
if = {
	limit = { exists = scope:te_pa_pje_who }
	te_pa_pje_open = { N = 1 KIND = 1 }
}
```
`struck.txt`
```
c:BEL ?= { every_scope_state = { set_variable = { name = te_aw_city value = 0.5 } } }
```
`attack.txt`
```
c:RUS = { set_variable = { name = te_io_ch_ag value = 1 days = 730 } }
```

## Run
`start --as FRA --slow-load 3 --unresponsive-s 120 --owner-confirmed-busy --add-mod <variant> --add-mod <console> --setup ... --permission "..."`, with no `--save`: the Holy Alliance exists only in a game that began with this build. If memory or the fixture run fails, don't retry: stop and report. Watch the commit charge every 30 s; at 53 GB or more, or under 300 MB of RAM free for over a minute, `stop --force` and report.

Crops at full resolution. On every page look for raw keys, blanks, cut-off or overlapping text, missing pictures, and figures that don't add up. Do the steps in this order; if time runs short, stop where you are.

1. `enter-game`, `advance 35`. Then error.log and debug.log: every distinct line that names a `te_io_` or `te_ll_` file, key, effect, trigger, variable or modifier, `te_organizations.gui`, or `te_pa_pledge_due`. Look above all for "variable not set" on te_io_u_15, te_io_ga or te_io_ch. This matters most; repeat it at the end.
2. The window (Diplomacy panel, Overview, the button at the foot). The list: the Catholic Church and the Holy Alliance, which should have Russia, Austria and Prussia. Crop the list and the Holy Alliance's page as France. The Church's page must show no dues and no chair line.
3. `run-setup pledge`, then open the journal: the pledge's entry should end with a line like "Deadline: January 1838". Crop it. If no company took it, say so and go on.
4. `run-setup tech`. Found an Organization: crop the page with all six purposes. Pick Standards. In the ready-made sets press Concert, then Close Union: one set stays pressed, and Show Each Rule matches it (crop both). Then, in the rules, set Dues to 0.25%, for the poorer members, and a rotating chair. Crop, press Found It, then read the new body's te_io_u_1 to te_io_u_16 and say whether they are what was chosen.
5. Found the Red Cross the same way (purpose Relief). Crop its page: the host, the conventions, the giving buttons. Hover the host, a convention and a giving button. Press Propose for the next convention if it can be pressed (or say why it is grey).
6. `run-setup struck`, `advance 32`. If debug.log has no `TE_ORGANIZATIONS appeal`, advance another 32. Expected: an appeal for Belgium with `met` above 0. Crop the Red Cross's page with the appeal, press Give Double, read whether a struck Belgian state has the modifier te_io_rc_relief, and crop that state's modifier tooltip if it is quick.
7. The Standards body over one monthly pulse: read te_io_dp, te_io_dq, and every member's treasury before and after; what is paid should equal what is received, and the page's yearly figure should be 12 times ours. Say if it has only one member. debug.log: `TE_ORGANIZATIONS chair`.
8. `run-setup attack`, reopen the Church's page: Act Against Russia, press it, crop the motion, vote for it, and `advance` until the vote ends. Did it carry, is Russia condemned (its modifier and the page), and did every other running vote end properly?
9. `tag RUS`, the Holy Alliance's page as a member: crop it, hover the campaign button, press it for whatever country it offers, crop the motion.
10. `tag FRA`. If a vote to expel or to act is open somewhere France sits with a great-power veto rule, press Veto; otherwise skip this.
11. Logs again, as in 1. `python3 -m game_qa selfchecks`: every BROKEN.

Then `stop`, and confirm that everything was restored.

## Report
Per step: passed, failed (exact log lines and figures), or skipped. Then peak commit charge, free space on C: before and after, whether the restore was clean and the laptop is free. Keep the run folder; name its path and the crops. Attach the crops where the thread can see them if you can. FIRST send one line as soon as the game is closed and restored, before writing the full report.
