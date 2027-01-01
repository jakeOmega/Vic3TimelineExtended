# Laptop game: cease-fire lines after the edge-case fixes, one game, about 40 minutes

Settles items 1 and 3 to 8 of `docs/testing/cease-fire-playtest.md`, "Questions for the next game". Item 2, whether the AI offers, needs a long run.
**Run 2027-01-01 on d4be51c5.** Results: `docs/testing/cease-fire-playtest.md`, "The game of 2027-01-01". Step 8 came too late: France had won. To stage it again,
sign for Sardinia as soon as Savoy is occupied.

Four wars are staged in the February 1836 save: France on Sardinia (for the island), Austria on Sardinia (for Savoy, a war of its own), Russia on Persia
(for Tabriz), and Greece on the Ottomans with Britain behind it. Sardinia also gets a line with Tuscany, of the same people.

## Permission (for --permission and --owner-confirmed-busy)
Jake's standing yes for short laptop checks (2026-12-23 22:43Z) and for the missing graphics reading there (2026-12-24 10:57Z). Conditions: no game
open, nobody using the laptop.

## Never
Launch except through `python3 -m game_qa` (read `.claude/skills/game-qa/SKILL.md` first). Touch the installed mod folder. Load a save that isn't a
harness copy. Delete what another thread made. Kill any program but the harness's own game. Resolve a hold: stop and report.
Add a setup to the running game.

## Before launching (any one missing: stop and report the figures)
No game or launcher running, nobody at the laptop, no screen saver up, wall charger, battery 30% or more, Steam running and signed in, 6 GB or more of
RAM free and under about 16.5 GB committed once the build is done and WSL is idle. While loading: `stop --force` at 53 GB committed.

## Build
In `~/src/Vic3TimelineExtended-qa` (`git status` first; someone's uncommitted work there: use a separate worktree), check out the commit that the
coordinator's go names, detached.

    P=docs/testing/probes/cease_fire_2027_01_01
    V=/mnt/c/vic3te-data/variants
    .venv/bin/python scripts/analysis/qa_build_variant.py $V/cfl --switches $V/cfl_on --on te_cease_fire_on
    mkdir -p $V/cfl_on/common/script_values
    sed 's/^te_cfl_min_months = 6/te_cfl_min_months = 1/' common/script_values/te_cease_fire_values.txt > $V/cfl_on/common/script_values/te_cease_fire_values.txt
    grep -n -A1 "^te_cease_fire_on" $V/cfl_on/common/scripted_triggers/te_cease_fire_triggers.txt     # always = yes
    grep -n "^te_cfl_min_months" $V/cfl_on/common/script_values/te_cease_fire_values.txt              # 1

An offer is possible after a month instead of six: for this game only.

## Start

    python3 -m game_qa start --permission "..." --as GBR --slow-load 3 --owner-confirmed-busy --unresponsive-s 120 --capture \
      --save te_qa_copy_laptoptrial_20261223 --add-mod 'C:\vic3te-data\variants\cfl' --add-mod 'C:\vic3te-data\variants\cfl_on' \
      --setup stage=$P/stage.txt --setup look=$P/look.txt --setup wish=$P/wish.txt --setup sign_sar=$P/sign_sar.txt \
      --setup sign_per=$P/sign_per.txt --setup sign_gre=$P/sign_gre.txt --setup puppet=$P/puppet.txt

## Steps
Lines named here are in debug.log: `QA `, `TE_CFL`, `TE_SELF_CHECK`. After each `advance`, read error.log for `te_cfl_` and `te_cease_fire`.

| # | Do | Right if |
|---|---|---|
| 1 | `look`, `stage`, `advance 2`, `look` | four wars with the initiator and target meant, Britain in Greece's; `QA goal` names Savoy for Austria and the island for France (note whether the capital is named too); `infamy` of France, Austria, Russia and Greece before and after tells whether a goal given by script costs infamy |
| 2 | `puppet`, `look` | writes who is the target of Prussia's play on Luxembourg: it, or the Netherlands |
| 3 | `advance 30` and `look`, until France holds Savoy and Russia holds a Persian state other than a capital. At most 150 days in all | Savoy: `stays: another war's goal`, and no `would go`. Tabriz, if Russia holds it: `would go` and `own goal covers it`. Any other Persian state: `would go` alone |
| 4 | `wish` | each figure is a number; a side that is far stronger reads lower than without it (Russia, France) |
| 5 | `tag FRA`, Sardinia's diplomacy, hover Offer an Armistice. Picture of the tooltip. Open the offer, picture of it and of Sardinia's reasons. Don't send it | Savoy is said to stay; Sardinia's line with Tuscany is said to stay and no new one to be drawn; the infamy is 0; the sum of the reasons is `wish` of Sardinia toward France (within rounding); no raw key, no blank |
| 6 | `tag RUS`, the same on Persia, and send it if Persia would accept | each state once, infamy only for what isn't Tabriz |
| 7 | `tag GBR`. If step 6 sent nothing: `sign_per`. `advance 6`, `look` | `TE_CFL signing` and then `day_after`: **the difference for Russia is the refund**. `cfl_land_moved` OK, the states are Russia's, infamy rose by what the offer said, a line between the two stands |
| 8 | `sign_sar`, `advance 6`, `look` | `TE_CFL no_line`; Savoy is Sardinia's; Austria's war goes on and its goal is still on Savoy; Sardinia's line with Tuscany stands |
| 9 | `sign_gre`, `advance 2`, `look`, `events` | `TE_CFL ally` for Britain with `must_agree=1`; if either signer holds land of the other, Britain gets te_cfl.13: picture, `pick 1`, `advance 2`, and the war goes on with nothing pending |
| 10 | `selfchecks` | nothing BROKEN that starts `cfl_` |

Most important if time runs short: 1, 3, 7, 8, 5. France hasn't taken Savoy after 150 days: do 8 anyway for the line, and report the rest as not seen.
A tag switch gives that country's army to the player: switch back to GBR before any `advance`.

## End
`stop`, always. Copy debug.log and error.log out of the run folder first. Remove only `variants/cfl` and `variants/cfl_on`. Report the numbers of each step,
every error line that names the files above, the peak of memory and the pictures. Tell the coordinator that the laptop is free.
