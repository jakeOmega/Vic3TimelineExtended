# Second overnight AI game, December 31, 2026: results

Late AI game observed as Tonga, from an October 1, 1975 save, on the test PC. Build: `ae7c4558ce` (main `192ba803c` plus this kit), loaded over the installed public 1.9.1 as a separate mod folder, with the log add-on in `../variant`. Times are UTC-7.

## What was played

| Part | From | To | How it ended |
|---|---|---|---|
| 1 | October 1, 1975 | June 30, 1976 | froze at a typed date read just after the July 1 autosave |
| 2 | July 1, 1976 save | about July 3 | froze at the first typed date read |
| 3 | July 1, 1976 save | about August 1 | nothing typed in this stretch; froze by itself |
| 4 | July 1, 1976 save | about July 3 | stricter "is it paused?" check; froze at the first typed date read |
| B to F | July 1, 1976 save | see the freeze table | one unbroken stretch each, nothing typed |

Part 1 took 6.2 to 7.3 seconds a game day, with a date read every few days.

## Save and reload

Checked on the July 1, 1976 autosave: last monthly lines before it (July 1) against the first after loading it (August 1).

- 11 of 11 organizations are the same: founder, members, rules r1 to r16.
- The one chaired organization keeps its chair (Japan). The nuclear taboo is 44 before and after.
- Run F, from the same save, adds September 1976 to March 1977 (`read_onl2-run-f.txt`; the game no longer had its July and August log files). Against July 1, 10 of 11 organizations are the same in September and one has a member fewer. Later on, chairs change hands and two rules move, as they should.
- Not covered: dues and funds (no organization had either in this game).

## The freezes

There are two, and their stacks differ (`freeze/stacks.txt`).

**1. The tool's date read (parts 1, 2 and 4).** The harness types `event te_qa.1` when it takes the game for paused. `error.log` then says "Random is blocked by thread N". In part 4, N is 92888, which is also the one busy thread in the sample, while the main thread waits. So a day was still being worked out when the command arrived. The harness compares CPU use with 60% of the paused baseline (1.5 to 2.0 cores here), and a day running on one thread can look like a pause. Raising the check to 8 samples and at least 1.15 cores did not help. With nothing typed, the same save passed July 1 in every run (part 3 and the runs below). See issues 1963 and 2758.

**2. The map-drawing freeze (part 3, and March 1974 on December 29).** It comes with nothing typed. Two cores are busy, the logs stop, and the window is dead for more than 5 minutes. The main thread waits at the same nine innermost frames in both years (through `victoria3.exe+282b614`), and a worker spins in the same routine (`+3e21043`, `+3e2116a`, `+3e21702`; in 1974 `+3e2117a`).

Unbroken runs from the July 1, 1976 save, to look for freeze 2:

| Run | Mod | Debug mode | Log add-on | Script debugger | Real time | Reached | Froze |
|---|---|---|---|---|---|---|---|
| part 3 | newer build | yes | yes | yes | about 3 min | August 1, 1976 | yes |
| B | public 1.9.1 | no | no | no | 15 min | March 9, 1977 | no |
| C | public 1.9.1 | yes | no | no | 15 min | March 30, 1977 | no |
| D | newer build | no | no | no | 15 min | March 22, 1977 | no |
| E | newer build | yes | no | no | 15 min | April 6, 1977 | no |
| F | newer build | yes | yes | yes | 15 min | March 22, 1977 | no |

Reading: 75 minutes of unbroken play in five runs without freeze 2, so it is occasional and none of these settings brings it back by itself. One run of each kind cannot rule any of them out, nor show that players never meet it. Run F differs from part 3 in one way: the harness had its small overlay folder loaded and its script debugger client connected in part 3. The March 1974 freezes had the same harness setup. D and F ended on the same date with the same figures for Tonga, although their settings differ, which points to timing between threads rather than to the state of the game.

## Script errors and self-checks

Lists: `script-errors.txt` (parts 1 to 4), `script-errors-public-1.9.1.txt` (B, C), `script-errors-build-1231.txt` (D onward); `*` marks a file of the mod. For the unbroken runs the game keeps only its newest log files, so errors from early in the load are missing there.

- `te_io_rules_values.txt:407` reads `te_io_u_15` before it is set: 1,085 times (three entries each) in part 1, only from the load until the first monthly rules fill. Check that it is set before comparing.
- `te_vanilla_women_in_office.txt:174-186` reads the popularity of the Rural Folk leader of Bagirmi, who has none: 3 times. Vanilla's own triggers complain about the same missing leader far more often.
- `TE_SELF_CHECK BROKEN reb_civil_war_handover seat=Moluccas`, December 27, 1975, in part 1. The owner is Moluccas itself.
- `TE_SELF_CHECK BROKEN aw_ai_bases`, January 1977: 13 of 27 ordered bases built on 1.9.1 (B and C), 12 of 26 on the newer build (D, E and F). The check wants half.
- `TE_SELF_CHECK OK org_assassin_exec`, October 1, 1976, in run E.
- No error names the log add-on, nuclear or shared-intelligence scripts in parts 1 to 4.

## Memory

At most about 35 GB in use by the game. Free memory fell to 0.8 GB at one look in run B and 4.0 GB in part 1.

## Files

- `read_onl.txt`, `read_onl2.txt`: output of the kit's readers for parts 1 to 4.
- `read_onl-run-f.txt`, `read_onl2-run-f.txt`: the same for run F (September 1976 on); the second also repeats part 1 for comparison.
- `selfchecks.txt`: self-check lines of parts 1 to 4.
- `freeze/part1.txt` to `part4.txt`: last 200 lines of both logs, the "Random is blocked" lines with 30 lines before them, and the harness's last settle readings where it wrote any (parts 2 to 4 froze before it did).
- `freeze/stacks.txt`: the stack samples side by side.
