# Second laptop game: the chair, the veto, the common fund and a reload

Plan only. NOT to be launched until the coordinator says the laptop is free. One game as France, from 1836, about 8 game months, shared with the "Build new kinds of organizations" thread. The rules for the laptop (permission, never, before launching, memory, report) are those of `../laptop-check-leagues-red-cross-rules.md`; take them over whole, with the permission checked again on the day.

Test copy: commit **cb0b107bed920637691830e13460c58f9483343e** on the branch `claude/organizations-home-soil` (that branch's own PR, 3358, is merged; the name is only reused). It is a throwaway merge of main 1172341c, PR 3323 (b3b179e4) and PR 3348 (597a865a, which contains 3346). All 20 quick checks and 266 organization tests pass on it; the full test suite was not run on it. Every script and engine name in the setups exists in it. None of the new setups has run in a game. Never merge this commit into main.

## The crash of the first game
Not a script reload, as this plan first said. The tool was asking the paused game four questions, and the first was whether Russia has `te_io_mod_foe`, a modifier that doesn't exist in the mod. The game logged a failed check of that name and died in the same second (details at the end of `../laptop-report-2026-12-31.md`). The wrong name is the likely cause, not proven. So:
- **Look up every modifier name in the repo before asking the game for it.** Ask for nothing by a guessed name. The Church's penalty is `te_io_mod_xfth`; the relief is `te_io_rc_relief`.
- The game died at the end of that question or the start of the next, `c:BEL.capital.modifier:state_mortality_mult`, so don't type that one either: read the relief's strength from the state's tooltip.
- As a precaution, every setup is given at `start`: no `add-setup`, `gui-show` or deploy while the game runs. If a reading is missing, go without it.
- If it crashes again, copy the crash folder's text files and the last lines of debug.log before anything else.

## Setups (in `setups/`)
All of them find the organization by founder France and purpose Standards, so found exactly one such body. They write `TE_QA2` lines to debug.log.

| Setup | What it does |
|---|---|
| `tech` | France gets Railways and Modern Nursing |
| `look` | logs members, the sixteen rules, the chair, its months left, the motion, the fund |
| `dues_before`, `dues_pay`, `dues_sum` | what every member has; a copy of the mod's own payment; each member's change and the two totals |
| `carry` | the open motion gets 9,000 votes for and closes at the next pulse |
| `carry_plain` | the same with the great-power veto switched off (rule 2 set to 3) |
| `idle` | a new motion may be made at once |
| `chair_soon` | the chair's term ends at the next pulse, and no AI motion comes first |
| `chair_france` | France is in the chair for 12 months, and a motion may be made |
| `attack` | the use of dues becomes members under attack; one small member counts as attacked by the USA, with no real play |
| `fund_off` | the use of dues goes back to poorer members |
| `si_tech`, `si_found`, `si_nets`, `si_look` | shared intelligence (step 12): the technology and the ministry for France, Great Britain, Prussia, Austria and Spain, influence for the first three; the organization itself, of those three; a British network in Spain and an Austrian one in Great Britain, both 80; each pool, member and operation |
| `hs_setup`, `hs_late`, `hs_late_war`, `hs_home`, `hs_colony`, `hs_look` | home soil (step 13): the organization; the attacks; who was attacked, called and is at war with Russia |
| `jp_tech`, `jp_lock`, `jp_look`, `jp_fill` | joint projects (step 11): the technologies; whether Great Britain may build the Channel Tunnel itself; each project and member; the rest of the bill, paid in the same proportions |

Plus `struck` (Belgium counts as bombed) and `church_attack` (the Church may act against Russia), from the first game's check. All the setups are in the folder; nothing has to be fetched elsewhere.

## Steps
Read debug.log for `TE_QA2` and `TE_ORGANIZATIONS`, and error.log for `te_io_`, after each `advance`.

1. `enter-game`, `run-setup tech`. Found a Standards body: Concert's set, then by hand great-power veto for big decisions, a rotating chair, dues 0.25%, for poorer members. Russia must be among the members. `look`: rules 2, 8, 15, 16 read 4, 3, 3, 1 and the chair is France.
2. **All dues.** Time stays stopped: `dues_before`, `dues_pay`, `dues_sum`. Expected: `out` and `in` equal but for sign, within 1. If every change is 0, the change isn't visible yet: say so, don't call it a fault. `dues_before` also logs a `share=` line for each member, with what it pays and gets and whether it is unrecognized. Expected (Jake's rule of 2026-12-31): China gets about £3,600 a month where it got about £35,700 before, Morocco about £35, and the recognized poorer members more than China for their size, up to 2% of their GDP a year. Report those three, the recognized member that gets the most, and what everyone pays. Crop the hover of Dues Pay For: Poorer Members.
3. **A veto on a motion that would carry.** As France propose that the chair be elected. `tag RUS`, open the body, press Veto, `run-setup carry`, `advance 32`. Expected: a `TE_ORGANIZATIONS veto` line; `look` still shows rule 8 as 3. The page's past motion says who vetoed: crop it. Another great power may veto too, and the line names only the last.
4. **The chair rotates.** `tag FRA`, `chair_soon`, `advance 32`, `look`; then the same again. Expected: two `TE_ORGANIZATIONS chair rule=3` lines with two different countries, neither France, 12 months each.
5. **The same motion without a veto.** `chair_france`, propose the elected chair again, `carry_plain`, `advance 32`. Expected: it carries; `chair rule=4` with the leading member, 2 months.
6. **An election.** `advance 32`: the event asks France whom it backs; crop it and back someone other than France. `advance 32`: a `chair rule=4` line, and `look` shows 36 months.
7. **The fund.** `attack` just before a pulse, `advance 32`, `look`. Expected: a `TE_ORGANIZATIONS relief` line for the country named in `attacked=`, and a fund above 0 (a month's dues less what it got; `due=` is the full amount). Then `fund_off`, `advance 32`, `look`: no fund line.
8. **Red Cross** (its thread's): as France found the Red Cross first (purpose Relief). Then `struck`, wait for `TE_ORGANIZATIONS appeal`, then a full month more. Read the strength of the relief on a struck state (its modifier tooltip). No line of `te_io_relief_effects.txt` in error.log.
9. **Church** (its thread's): `church_attack`, propose Act Against Russia, let the vote end, then keep the Church's page open with that past motion on it for half a minute. No `te_io_k` line in error.log.
10. **Save and reload, last**, because it uses the most memory and everything else is on file by then. Copy the logs first. Skip it if more than 45 GB is committed. `look`, save from the game's menu as `te_qa_orgs2`, load that save, `look` again. Expected: the two lines are the same, and the page opens. Then `advance 32` and look for new `te_io_` errors.

11. **Joint projects** (its thread's, PR 3346, in the test copy; before step 10).
    - *Locked:* `run-setup jp_tech`, `jp_lock`. Expected: `lock tunnel=locked`. `tag GBR`: crop the hover on the Channel Tunnel in the Home Counties' construction list, which should say an international organization builds it.
    - *Alone:* still as Great Britain, open Found an Organization, A Joint Project, Channel Tunnel, leave every other country out, found it. Expected: it can be founded, `project_begun work=3 members=1`, and it is still there after `advance 32`.
    - *Split:* `tag FRA`, found the Space Station with every willing country. After two pulses, France pays double (press Pay Double before the second) and `jp_look`. Expected: `week` / `gdp` the same for every member that pays its share and twice that for France; the sum of `week` x 52 / 12 is what `paid` grew by in the month after.
    - *Reward:* `jp_fill`, `advance 34`, `jp_look`. Expected: `project_done` for works 3 and 4, two `TE_SELF_CHECK OK te_io_joint_built`, Great Britain's reward 1, and France's about twice the others' (at most 1.5), since `jp_fill` only scales up what each has paid. Crop France's modifier and the page. Look at the country's Modifiers list for the prestige line.

12. **Shared intelligence** (its thread's, PR 3348, in the test copy; before step 10).
    - *Found:* `run-setup si_tech`, `advance 32`. As France open Found an Organization, Shared Intelligence, for anyone, and crop the page, but don't found it: `run-setup si_found` does, with Great Britain and Prussia, so that nothing hangs on who is willing. If `TE_QA2 si founded` is missing, skip the step. Crop the organization's page.
    - *The bonus holds still:* `si_look`, `advance 32`, `si_look`, `advance 32`, `si_look`. Expected: `capacity` is above `own`, and between the last two a member's `bonus` moves only if some member's `own` or `share` did. A `bonus`, `own` or `share` that climbs every month with no new institution level behind it is the fault to look for.
    - *Networks:* France funds its agency and starts Industrial Espionage against Spain, which `si_tech` gave technologies France lacks (any other operation on Spain does too). `si_nets` just before a pulse, `advance 32`, `si_look`. Expected: `net=` is what a network of about 40 gives though France's own is new. Crop the operation's detection hover.
    - *The leak, while other steps use the months:* `network_found member=Great Britain by=Austria` in debug.log, then `pool_leak=` in `si_look`, and Great Britain named on the page. It is 13% a month, so none in six months (about 43%) is no fault.

13. **Attack on home soil** (in main since PR 3358; before step 10, after everything else, because it starts wars). First `tag PRU`, so that every member is an AI. `run-setup hs_setup` founds a defense organization of Great Britain, Belgium and France that calls only for home soil in Europe. If `TE_QA2 hs founded` is missing, skip the step.
    - *The later call, and AI members joining a war:* `run-setup hs_late` (Russia demands a French home state, near war), `advance 2`, `hs_look`. Expected: `attacked=France`, `sat_in_defense=yes`, no `called=yes`. `advance` until it is a war and 3 days more, `hs_look`. Expected: `called=yes`, and `at_war_with_russia=` for Great Britain and Belgium besides France; the setup makes them 95% ready to answer. If they are called but not at war, the AI's `join_war` doesn't work: this has never been seen working, so it matters most here. If France backs down before the war, use `hs_late_war`, which opens as a war.
    - *Home calls at once:* `hs_home` (Russia humiliates Belgium), `advance 2`, `hs_look`. Expected: `attacked=Belgium` with `called=yes`. It needs all Belgium's states incorporated: if it isn't called, read that first. A member already at war with Russia is rightly not asked.
    - *A colony calls nobody* (only if time is left): `hs_colony` (the USA demands a British state outside Europe), `advance 3`, `hs_look`, then until it is a war, `hs_look`. Expected: `attacked=Great Britain` without `called=yes`, unless the USA has also demanded something in Europe or a British home state is occupied.

## Order: one launch, the steps share their months

About eight pulses. Each row ends with `advance 32` and a look at both logs.

| Pulse | Before it |
|---|---|
| 1 | `tech`, `jp_tech`, `si_tech`, `jp_lock`; step 1; step 2 with time stopped; the Channel Tunnel as Great Britain and the Space Station as France (11); step 3's proposal, Russia's veto and `carry`; found the Red Cross, `struck` (8) |
| 2 | read the veto; `si_found`, `si_look`; `church_attack` and its motion (9); `chair_soon` (4); the agency's operation in Spain (12); Pay Double (11) |
| 3 | `si_look`, `jp_look`; `chair_soon` again; `si_nets` |
| 4 | `si_look`, `jp_look`; `chair_france`, the proposal, `carry_plain` (5); `jp_fill` |
| 5 | `jp_look`; answer the election's event during the month (6); `attack` (7) |
| 6 | `look`: the chair and the relief; `fund_off` |
| 7 and 8 | step 13, by days, not by pulses |
| last | step 10, save and reload |

If time runs short: 3, 4 and 7 matter most, then the later call in 13, then Split and Reward in 11 and the first two parts of 12 (both PRs wait for this game), then 10, then 2, 8, 9. Leave out pictures that no step's expected line asks for.
