# System improvement proposals: second console session (2026-12-18)

Follow-up to `docs/testing/system-proposals-evidence-2026-12-18.md` (PR #2744, "the first report"). It confirms today's three fixes in game, #2738 (PR #2748), #2735 (PR #2749) and #1787 (PR #2750), and reads the checks the first session couldn't. Read-and-report: no gameplay script changed. Bugs found are recorded with their evidence, each with a GitHub issue.

Build: `main` at `a8d612f07` (#2749 merged), deployed with `./scripts/deploy.sh --apply`; the dry run afterwards listed no file. Victoria 3 1.15.3, the owner's playset (`--playset current`). Launches at the owner's grant in the task prompt: "I grant game launches for this task today (Jake, 2026-12-18), one game instance at a time, through `python3 -m game_qa` only."

## Summary

| Item | Result | Why |
|---|---|---|
| 1. #2738: the session survives an `advance` whose read event doesn't stop | **OK**, with a **CONCERN** filed as #2758 | Three times on the 2008 save the latch held: `run-setup`, `read` and the `selfchecks` flush were refused with nothing typed, and `stop` restored (`held: false`). But `advance`'s own date read still meets a running tick (`Random is blocked by thread …`); the tick settle passes at 2.0 s regardless. |
| 2. #1787: Peru's capital site and construction | **OK** (three weeks, not four) | Peru went from no site and 0 points to a capital site kept at every weekly read and 885 points by 12.18; Norway recovered too. PR 2750's self-check `construction_capital_site_kept` logged OK in the 1952 game. The fourth week was out of reach: each 2008 session that went past 12.18 lost its pause by 12.25 (item 1). |
| 3. #2735: no `ch_world_event_sguis` or `ch_cultural_institutes_on` lines | **OK** | None in 680,791 lines of the 1952 session's `error.log`, which ran to 1954.5.14 with another country hosting the cup and the panel open; none in any session's validator pass. |
| 4. Judiciary phases 2–4 | **OK** for 14, 15, 16 (Comply) and 20; the rest **not read** | Expedite's tooltip, the `judiciary_law_type_variable` self-check, the case filed and Struck Down six months later naming the law, Comply restoring the law (+5, Ruling Obeyed); the suspension of habeas corpus held a month at war and lapsed within a month of peace beside a control that kept it. Unread: 13, Defy, Pack, 17–19, 21–30. |
| 5. `nd_reach_state_adjacency`, `nd_icbm_force_sum` | **OK**, both | Logged from each check's own step, run paused after a re-arm. On the 2008 save the reach check's pulse has no country to run for, and the ICBM check's third pulse falls where every session lost its pause. |
| 6. `automation_quotas` | **OK** | The engine moved every building off the withdrawn methods within 11 days (281 to 0 in Brazil, 235 to 0 in Japan); the check's own pulse step logged OK. |
| 7. A frozen treaty article keeps its modifier? | **Answered: no** | The target of BYZ's frozen Crisis Resolution reads none of the article's modifier (legitimacy floor 0); five unfrozen targets read its 40. |
| Found on the way | 2 **BROKEN** self-checks, filed | `ch_sp_picker` (#2759; the Specialties picker of #2746, in its first game) and `pa_works_hq_input` (#2760, twice; its test is swamped by other buyers, so the verdict is unsupported). |

## Sessions

Eight sessions, one game at a time, each started and stopped through `python3 -m game_qa` from a worktree of this branch. Each save is a harness copy in `save games/`, `cmp`-identical to the owner's save, made while no session ran.

| Session | Run (`/mnt/d/vic3_qa_backups/runs/…`) | Save copy (owner's save) | Played | Items | Stop |
|---|---|---|---|---|---|
| C | `20261218T213300Z` | `te_qa_copy_rom2062_20261218` (`politeia of the romans_2062_02_27.v3`) | BYZ | 7 | restored, `held: false` |
| A | `20261218T213640Z` | `te_qa_copy_peu2008_20261218` (`ottoman caliphate_2008_11_30.v3`) | DAR | 1, 2 | restored after `left_running` |
| A2 | `20261218T214658Z` | the same | DAR | 1, 2 | restored after `left_running` |
| A3 | `20261218T215422Z` | the same | DAR | 1, 2 | restored after `left_running` |
| A4 | `20261218T220247Z` | the same | DAR | 5, 6 | restored |
| B1 | `20261218T221055Z` | `te_qa_copy_ott1952_20261218` (`ottoman caliphate_1952_02_20.v3`) | DAR, then AUS | 4 (14), stopped to fix a setup | restored |
| B2 | `20261218T221612Z` | the same | AUS, then DAR | 3, 4 (14–16, 20 without a verdict) | restored |
| B3 | `20261218T230521Z` | the same | DAR, then LAT | 4 (20) | restored |

All with `--playset current --unresponsive-s 120`. Every stop: `outcome: restored`, `held: false`, `overlay_kept: false`, `playset_restored: true`, nothing removed. `doctor` after the last: ok, no problems, no Victoria 3 process. The setups are in the appendix, verbatim; the runs keep only their names.

## Item 1. #2738: does a session survive an `advance` whose read event doesn't stop in time?

**Ran:** session A, `20261218T213640Z`: `start --as DAR --save te_qa_copy_peu2008_20261218 --playset current --unresponsive-s 120`, started 21:38Z, on a copy of the owner's `ottoman caliphate_2008_11_30.v3` (`cmp`-identical). Two `advance 7` calls passed: 2008.11.30 to 12.11 in 3 rounds, then to 12.18 in 2. The third `advance 7` (21:43:41Z) lost its pause one day in:

```
"outcome": "left_running", "reached": [2008, 12, 19], "tick_settle": [{"settled_after_s": 3.0, "baseline_cores": 2.76}],
"detail": "left_running: a round failed once its first pause key had been tried (no_stop: the game did not stop at the read event within 15 s; it was not typed again: the console history cannot show it: its last line was the command already (a read straight after a read), or it gained a line of it, or it was rewritten): the game may be running unpaused; enter_game and advance are refused until stop"
```

**How the harness answered afterwards.** The next `run-setup cm_watch` and `read` were each refused, exit 2, with nothing typed and `next: python3 -m game_qa stop`. `selfchecks` read the log without its flush:

```
"flushed": false, "not_flushed": {"refused": "left_running", "detail": "left_running: an earlier verb may have left the game running unpaused, and a console command that runs script (an event, an event option, any `console` text) can crash the game when it meets a running tick (#1963, #2738): nothing was typed. Stop the session; `tag`, `press`, `click`, `shot` and the profiler's verbs still work until then"}
```

`shot` worked. It showed the game paused on 25 December 2008, with the console's input line holding an unentered `event te_qa.` that the harness never sent. `stop` (21:44:10Z to 21:44:32Z) answered `outcome: restored`, `held: false`, `overlay_kept: false`, `playset_restored: true`, 51 files put back, none removed. `doctor` afterwards: ok, no problems, no Victoria 3 process.

**Verdict: OK for what #2748 fixed.** The session survived, nothing that runs script was typed after the latch, and the restore was clean. The same held in two more sessions on the same save (A2 `20261218T214658Z`, A3 `20261218T215422Z`, each `advance 35` from 2008.11.30, each `left_running` with `no_stop` after 12.18 and 12.23, each stopped `restored`, `held: false`).

**CONCERN: the other half of #2738 is still open, filed as #2758.** `advance`'s own date read is still typed into a running tick. In every failing round, the game logged the read meeting a tick straight after the tick settle had passed:

```
[14:59:53][console.cpp:1175]: Running console command: select_event_option list
[14:59:54][console.cpp:1175]: Running console command: event te_qa.1
[14:59:54][consolecmdimpl.cpp:1372]: Random is blocked by thread 41252
Calling random inside forbidden area:
Source Location: C:\mnt\gsg\caligula\caligula\source\logic\consolecmdimpl.cpp:1372
[14:59:54][pdx_assert.cpp:641]: Assertion failed: Random should not be acquired by any other thread when trying to acquire access
```

(A3; the same lines at 14:43:26 in A and 14:51:59 in A2.) No session crashed this time, but this meeting is what crashed the first session of the day. All three lost the pause in the stretch from 12.19 to 12.25, the last two with Darülislam's own law enactment cancelled first (`dar_hold`), so its "We now have" window wasn't the cause. 14 of the 16 settles recorded across the four sessions on this save passed at the 2.0 s minimum. On the 1952 save (items 3 and 4) every advance passed: 35, 150, 10, 10, 150 four times, then 35 and 35 days, each round settled at 2.0 s. `_settle` waits for the CPU rate to be *at least* 0.6 of the paused rate, and a tick that runs at that rate or above reads as settled. That reading is inferred: the per-sample rates aren't recorded. #2758 asks for them first.

## Item 2. #1787: Peru's capital Construction Site and its construction points

**Ran:** sessions A, A2 and A3 on the same copy (`te_qa_copy_peu2008_20261218`, 2008.11.30), each from a fresh load. The `cm_watch` setup logs, for Peru and three countries the first report listed as stalled at 2008.11.30 (Antillean Confederation, Norway, Shan States): construction points (`modifier:country_construction_add`), queued projects (`num_queued_constructions`), Construction Sites, sites with `occupancy > 0`, and whether the capital has a site. In A2 and A3 a setup queued `cm_watch` at +7, +14, +21, +28 and +35 days (`trigger_event`), so the weekly lines logged while time passed with nothing typed. A read it at 12.11 and 12.18 by `run-setup` while paused.

The lines, verbatim, from A3. A2's are the same but for Antillean Confederation on 12.21 (676.78). A's reads at 12.11 and 12.18 give the same points as A3's 12.14 and 12.21, to within half a point:

```
QA_EVIDENCE cm country=PEU name=Peru points=0.00 queued=50 sites=0 staffed=0 capital_site=0 capital_staffed=0 date=November 30, 2008
QA_EVIDENCE cm country=PEU name=Peru points=0.09 queued=51 sites=1 staffed=1 capital_site=1 capital_staffed=1 date=December 7, 2008
QA_EVIDENCE cm country=PEU name=Peru points=0.09 queued=54 sites=2 staffed=2 capital_site=1 capital_staffed=1 date=December 14, 2008
QA_EVIDENCE cm country=PEU name=Peru points=885.13 queued=57 sites=3 staffed=2 capital_site=1 capital_staffed=1 date=December 21, 2008
QA_EVIDENCE cm country=ATL name=Antillean Confederation points=736.11 queued=44 sites=7 staffed=7 capital_site=1 capital_staffed=1 date=November 30, 2008
QA_EVIDENCE cm country=ATL name=Antillean Confederation points=682.86 queued=47 sites=7 staffed=7 capital_site=1 capital_staffed=1 date=December 7, 2008
QA_EVIDENCE cm country=ATL name=Antillean Confederation points=681.76 queued=46 sites=7 staffed=7 capital_site=1 capital_staffed=1 date=December 14, 2008
QA_EVIDENCE cm country=ATL name=Antillean Confederation points=677.24 queued=46 sites=7 staffed=7 capital_site=1 capital_staffed=1 date=December 21, 2008
QA_EVIDENCE cm country=NOR name=Norway points=0.99 queued=89 sites=1 staffed=1 capital_site=1 capital_staffed=1 date=November 30, 2008
QA_EVIDENCE cm country=NOR name=Norway points=0.09 queued=92 sites=2 staffed=2 capital_site=1 capital_staffed=1 date=December 7, 2008
QA_EVIDENCE cm country=NOR name=Norway points=458.99 queued=98 sites=3 staffed=3 capital_site=1 capital_staffed=1 date=December 14, 2008
QA_EVIDENCE cm country=NOR name=Norway points=529.46 queued=103 sites=3 staffed=3 capital_site=1 capital_staffed=1 date=December 21, 2008
QA_EVIDENCE cm country=D56 name=Shan States points=0.99 queued=95 sites=1 staffed=1 capital_site=1 capital_staffed=1 date=November 30, 2008
QA_EVIDENCE cm country=D56 name=Shan States points=0.00 queued=95 sites=1 staffed=1 capital_site=1 capital_staffed=1 date=December 7, 2008
QA_EVIDENCE cm country=D56 name=Shan States points=18.01 queued=95 sites=1 staffed=1 capital_site=1 capital_staffed=1 date=December 14, 2008
QA_EVIDENCE cm country=D56 name=Shan States points=18.25 queued=95 sites=1 staffed=1 capital_site=1 capital_staffed=1 date=December 21, 2008
```

`staffed` counts sites with `occupancy > 0`, which a site with no workers meets too, so read the points, not that column. The first report's "Atlantica" is ATL, named in the game as the Antillean Confederation (above).

**Verdict: OK, over three weeks, not the four asked.** Peru had no site at all on 2008.11.30. One went up at the capital within the first week and stayed at every weekly read. Peru's construction climbed from 0.09 to 885.13 by 12.18. Norway did the same (0.99 to 529), and Antillean Confederation, which never stalled, stayed level at about 680. Shan States has kept its capital site but runs at 18 points with 95 projects queued. That is no stall of the #1787 kind (a site that comes and goes); it is a small economy. PR 2750's own self-check needs 5,000 country-weeks, which no 2008 session reached. It did come round in the 1952 game of item 4 (session B2, 1952 to 1954), OK:

```
TE_SELF_CHECK OK construction_capital_site_kept weeks=5000 lost=0 (every AI capital's Construction Site was still there a week after the pulse placed or kept it)
```

**Why only three weeks:** each of the three sessions lost its pause between 12.19 and 12.25 (item 1, #2758), so the fourth weekly line (12.28) never logged. Three sessions gave the same figures. The remaining risk is a site lost in a later week, so a fourth week would add little.

## Item 3. #2735: Cultural Hegemony's World Events lines after 1953.11

**Ran:** session B2, `20261218T221612Z`, the same 1952 copy, played as Darülislam from 1952.9.18 (after item 4's Austrian steps) to 1954.5.14. `view panel:society:te_ch` opened the Cultural Hegemony panel at 1952.9.18 and again at 1954.5.14. It sits under the console, which covers the left fifth of the screen, so it couldn't be photographed, but a panel is drawn and evaluated whether or not it shows. Then four `advance 150` calls (1953.2.16, 1953.7.16, 1953.12.15, 1954.5.14; every round settled, none failed), with the live logs counted after each.

The owner's errors came from the boycott row's `scope:op = 2` and `= 3` branches, which run only while a world event has another country as host. At 1954.5.14:

| Read | Answer |
|---|---|
| `has_global_variable = ch_we_fair_stage` / `_games_stage` / `_cup_stage` | yes, yes, yes |
| `c:DAR = { ch_we_has_other_host = { E = cup } }` | **yes** (another country is building the cup: the old line 87's branch) |
| `c:DAR = { ch_we_has_other_host = { E = fair } }`, `{ E = games }` | no, no |
| `c:DAR = { has_journal_entry = je_cultural_hegemony }` | yes |

Lines naming `ch_world_event_sguis` or `ch_cultural_institutes_on`:

| Where | Lines | `ch_world_event_sguis` | `ch_cultural_institutes_on` |
|---|---|---|---|
| Live `error.log` and `error.1` to `.5`, after each of the four advances and 20 s after reopening the panel at 1954.5.14 | 1,556 to 10,431 a file | 0 | 0 |
| B2's copied `error.log` (the session's, kept by the harness across rotations) | 680,791 | 0 | 0 |
| B2's copied `debug.log` | | | 0 |
| The other seven sessions' copied logs (load-time validator pass included: 253 to 1,725 "is used but is never set" lines each in `debug.log`) | | 0 | 0 |

`git grep ch_cultural_institutes_on a8d612f07 -- common events gui` finds nothing, so the validator has nothing left to flag.

**Verdict: OK.** Neither line appears in a game that ran 27 months past 1952.2.20, almost six of them past the date the owner's errors began, with another country hosting the cup and the panel open. The copies can have gaps: the summary says the `debug.log` copy lost lines in the log's 11 rotations, and the `error.log` copy may have too. But the owner's errors were a steady stream of about 20 lines a second (15,317 in 12 minutes), which gaps can't hide.

## Item 4. Judiciary, phases 2–4

**Which list.** #2720 (merged earlier today) cut the play-test list. `docs/testing/judiciary-playtest.md` § "Phases 2–4" now holds only item 20, and items 13 to 30 are in its history (`1e1a86f9b^`). The task named item 14, so this section works the pre-cut items one session could reach: 14, 15 and 16 (Comply), and 20.

**Ran:** session B2, `20261218T221612Z`, `start --as DAR --save te_qa_copy_ott1952_20261218 --playset current --unresponsive-s 120`, on a copy of the owner's `ottoman caliphate_1952_02_20.v3` (`cmp`-identical, made before any session). Austria was played (`tag AUS`) from the challenge to the ruling. It has Constitutional Review, `te_jud_court_can_strike_laws = yes`, and a Judicial Independence of 100, and it had been enacting Ministry of Consumer Protection Established since 1951.10.4. An earlier start, B1 (`20261218T221055Z`), ran the same steps to the challenge and then stopped to fix the habeas setup (below). Its reads and self-check line match B2's.

### Item 14. Opening a challenge: OK

Read at 1952.2.20 before anything ran: `c:AUS.modifier:country_legislative_override_capacity_add` −6.2, `c:AUS = { enacting_any_law = yes }` yes, `te_jud_selfcheck_law_type_done` no (the check had not logged in this save yet; `jud_rearm` removed the flag anyway).

Override capacity: `jud_cap` ran four times (`add_modifier = { name = te_jud_algorithmic_capture multiplier = 2 days = 60 }`, +1 per unit, so +8 in all; a same-name `add_modifier` stacks). `has_modifier` then read yes, but the `modifier:` sum stays at the old figure until the next daily tick, and the event showed "Legislative Override Capacity: -6.2". Expedite has no capacity gate of its own, and a console `event` skips the event's trigger, so the event went ahead. Captured Court is the judiciary's monthly-managed modifier: the monthly refresh removes it and re-adds it only under Algorithmic Governance (`te_judiciary_effects.txt:153`), so Austria's next refresh removed it (`has_modifier` no by 1952.3.27, capacity −7.18 with Elite Grumbling's −1 in it). So the console grant didn't outlast the month. It didn't matter here.

`console "event minor_events_timelineextended.2"` as Austria, then `pick 1` (Expedite). The option's tooltip, cropped from the game at full resolution (`crop_07_expedite_tt2.png` in B1's run folder), ends:

> Judicial Independence -5
> Once the law passes it goes to the courts, which strike it down if Judicial Independence is at least 90 when they rule.

After the pick:

| Read | Answer |
|---|---|
| `c:AUS.var:te_judicial_independence` | 95 |
| `c:AUS = { has_variable = te_jud_challenge_pending }` | yes |
| `c:AUS = { var:te_jud_challenge_law ?= { this = law_type:law_ministry_of_consumer_protection } }` | yes |
| `c:AUS = { var:te_jud_replaced_law ?= { this = law_type:law_no_ministry_of_consumer_protection } }` | yes |
| `c:AUS.var:te_jud_challenge_tier` | 1 |

```
TE_SELF_CHECK OK judiciary_law_type_variable country=Austria
```

### Item 15. Filing and ruling: OK

`jud_pass` passed the forced law (`activate_law` of `var:te_jud_challenge_law`): Ministry of Consumer Protection Established in force, `enacting_any_law` no. After `advance 35` (to 1952.3.27, two rounds):

| Read (1952.3.27) | Answer |
|---|---|
| `c:AUS = { has_variable = te_jud_case_filed }` | yes |
| `c:AUS = { var:te_jud_case_law ?= { this = law_type:law_ministry_of_consumer_protection } }` | yes |
| `c:AUS = { var:te_jud_case_replaced ?= { this = law_type:law_no_ministry_of_consumer_protection } }` | yes |
| `c:AUS.var:te_jud_case_tier` | 1 |
| `c:AUS = { has_variable = te_jud_challenge_pending }` | no |

`advance 150` to 1952.8.27, then 10-day steps. Struck Down (`te_judiciary_events.3`) was pending at 1952.9.18, about six months after the filing, with the score at 95 (at least the 90 threshold). Its description (`crop_10_struck_down.png`) names the law:

> We forced **Ministry of Consumer Protection Established** through without the legislature's consent, and the challenge to it has reached the highest court. Today the court struck the act down.

### Item 16. Comply: OK. Defy and Pack: not read

Comply's tooltip (`crop_20_comply_tt.png`): "Austria enables law No Ministry of Consumer Protection (Law) in Ministry of Consumer Protection (Inactive)", "Austria gets Ruling Obeyed (Decaying) for 5 years, +5 Legitimacy", "Judicial Independence +5". Picked (`pick 0`, after first answering Austria's pending `ch_world_events.5`, which `pick` requires when the ruling's id is above 2^31 − 1):

| Read | Before | After |
|---|---|---|
| `c:AUS.var:te_judicial_independence` | 95 | 100 |
| `c:AUS = { has_law = law_type:law_no_ministry_of_consumer_protection }` | no | yes |
| `c:AUS = { has_law = law_type:law_ministry_of_consumer_protection }` | yes | no |
| `c:AUS = { has_modifier = te_jud_ruling_obeyed }` | no | yes |
| `c:AUS = { has_variable = te_jud_case_law }` | no (cleared when the event fired) | no |

The +5 landed at once, not "at the next monthly refresh" as the old item says: the option's `te_jud_gain` adds it in the option itself. That is the old list's wording, not a fault.

### Item 20. Habeas corpus lapses at peace: OK

**B2 first, which gives no verdict.** No country at war with a single enemy held a court law that can carry the Suspension of Habeas Corpus, so `hab_law` gave Russia (at war only with Kalmykia) Statutory Courts, and `hab_attach2` attached the suspension to Russia and to France (at war) as the control. `hab_peace` ended Russia's war by annexing Kalmykia (`annex`). Every line showed what was meant: Russia `at_war=0 habeas=1`, France `at_war=1 habeas=1`. A month later (1952.3.27) both had lost it, **France still at war**. The amendment's `ai_will_revoke` holds when any governing interest group stands against Secret Police (`common/amendments/te_judiciary_amendments.txt`). `c:FRA = { any_interest_group = { is_in_government = yes law_stance = { law = law_type:law_secret_police value < neutral } } }` read yes, and the same for Russia. So the AI may have revoked it in both, and Russia's loss can't be credited to the peace. In B1, its control, Zanzibar, read `at_war=1 habeas=1` straight after the attach. That is the positive control the first report lacked: a scripted `add_amendment` takes during a war.

**B3, the clean run:** session `20261218T230521Z`, a fresh load of the same copy. `hab_law` picked Latvia (at war only with Kalmykia, given Statutory Courts). `hab_attach3` attached the suspension to Latvia and to Lucca. Lucca was picked at war, with Statutory Courts, and with no governing group against Secret Police (`… value < neutral` read no), so the AI has no reason to revoke there. The session then played Latvia (`tag LAT`), so no AI held it either.

```
QA_EVIDENCE hab_law gave_statutory_courts country=LAT
QA_EVIDENCE hab_law enemy=KLM name=Kalmykia
QA_EVIDENCE hab_attach3 control=LUC name=Lucca date=February 20, 1952
QA_EVIDENCE hab_status country=LAT at_war=1 habeas=1 date=February 20, 1952
QA_EVIDENCE hab_status country=LUC at_war=1 habeas=1 date=February 20, 1952
                         (advance 35, both at war)
QA_EVIDENCE hab_status country=LAT at_war=1 habeas=1 date=March 27, 1952
QA_EVIDENCE hab_status country=LUC at_war=1 habeas=1 date=March 27, 1952
QA_EVIDENCE habeas peace_by_annex country=LAT date=March 27, 1952
QA_EVIDENCE hab_status country=LAT at_war=0 habeas=1 date=March 27, 1952
                         (advance 35)
QA_EVIDENCE hab_status country=LAT at_war=0 habeas=0 date=May 1, 1952
QA_EVIDENCE hab_status country=LUC at_war=1 habeas=1 date=May 1, 1952
```

`c:LAT = { modifier:country_amendment_lapses_at_peace_bool = yes }` read yes on 1952.3.27 (and for Lucca) and no on 1952.5.1, so the amendment's modifier block, the −20% ceiling with it, left with the amendment. Latvia kept Statutory Courts.

**Verdict: OK.** Held through a month of war, then lifted within a month of peace, while the control, still at war, kept it. An observation, not a fault: an AI government with a group against Secret Police drops the suspension within a month anyway (`ai_will_revoke`, France in B2). So the lapse at peace matters mostly for players and for AI governments that favor Secret Police.

### Items not read

13 (the law tooltips), 16's Defy and Pack (and The Enlarged Bench a year after Pack), 17 to 19, 21 to 30. Their setups weren't written; most need a law change or a court state of their own, one session each. #2720 left none of them on the list.

## Item 5. `nd_reach_state_adjacency` and `nd_icbm_force_sum`

**Ran:** session A4, `20261218T220247Z`, same copy at 2008.11.30, everything paused. Reads before anything ran: both done-flags `yes` (both checks had already reached a verdict earlier in this campaign, their lines lost), `any_country = { nd_fields_icbms = yes }` yes, `nd_state_adjacency_reads = yes` yes. The `rearm` setup removed both flags (read back `no`).

The weekly pulse can't produce either line on this save. `nd_reach_refresh` builds the reach only for countries armed without ICBMs, and in session A `any_country = { nd_is_armed = yes NOT = { nd_fields_icbms = yes } }` read `no`. The ICBM check needs three weekly pulses in a row after the re-arm. In session A its count read 1 for UNA, ZHO and DAR on 12.11, so the line was due about 12.25, the date each session lost its pause (item 1). So each check's own step ran from a setup, as the first report proposed:

- `icbm_step`: in each country that fields ICBMs, `nd_icbm_force_selfcheck = yes` four times in a row, which makes the third week in a row of its count. It reads the same `modifier:` sums the pulse reads; only the 14 days of declaration lag are skipped, and these forces were declared years earlier.
- `rsa_direct`: in each armed country, `save_scope_as = nd_reach_self` and then `nd_reach_state_adjacency_self_check = yes` where a test pair exists. The check measures `is_adjacent_to_state` from the attacker's scope, whether or not it holds ICBMs.

```
TE_SELF_CHECK OK nd_icbm_force_sum: Empire of the Great Qing's declared ICBM force reaches modifier: reads (counterforce k_add=1.00 expected=1.00, attack=1.50 at_least=1.50, pgm=1; control: this log's scaling_live line; date=November 30, 2008)
QA_EVIDENCE rsa_direct country=ZHO
TE_SELF_CHECK OK nd_reach_state_adjacency country=Empire of the Great Qing neighbor= adjacent=18 border=13 strategic=28 states=437 (is_adjacent_to_state reads some states of a land neighbor, not all)
```

Both done-flags then read `yes`. `selfchecks` (flushed) lists both as OK, `broken: []`.

**Verdict: OK, both.** The neighbor's name prints blank because a saved scope's name doesn't resolve in a `debug_log` (`.claude/skills/log-triage/lessons.md:392`; `ce_bloc_fill`'s `overlord=` does the same in older logs). It is Darülislam: `c:DAR = { any_scope_state = { count = 437 } }` yes, `c:ZHO = { has_strategic_land_adjacency = c:DAR }` yes, `c:ZHO = { has_war_with = c:DAR }` no. So `is_adjacent_to_state` reads 18 of Darülislam's 437 states from Qing, some and not all.

## Item 6. `automation_quotas`

**Ran:** session A4, after item 5. Darülislam's own enactment was cancelled first (`dar_hold`). The `quotas` setup had Brazil and Japan enact `law_human_labor_quotas` on 2008.11.30.

| Read | 2008.11.30, after the law | 2008.12.11 |
|---|---|---|
| `c:BRZ = { has_law = law_type:law_human_labor_quotas }` | yes | yes |
| `c:BRZ.te_ap_automated_levels` (live count) | 285 | **0** |
| `c:JAP.te_ap_automated_levels` | 229 | **0** |
| `c:BRZ.var:te_ap_automated` (last pulse's count) | 281 | 281 |
| `c:BRZ = { has_variable = te_ap_quota_months }` | no | no (Brazil's monthly pulse hadn't come) |
| `c:JAP = { has_variable = te_ap_quota_months }` | | yes (Japan's had) |

One `advance 7` (2008.11.30 to 12.11, three rounds, each settled in 2.0 s, no failure) let the engine move the buildings. The check needs two monthly pulses with the law, and Brazil's first hadn't come by 12.11. So `quota_step` ran the pulse's own effect, `te_ap_monthly_update = yes` (which ends in `te_ap_quotas_selfcheck`), twice in Brazil and twice in Japan. The live count is read each time, so the verdict rests on what the engine did to the buildings. Only the month between the two counts is skipped.

```
TE_SELF_CHECK OK automation_quotas country=BRZ before=281 now=0 (Human Labor Quotas moved every building off the robotic and AI-managed methods) date=December 11, 2008
```

Afterwards: `te_ap_quota_checked` yes, Brazil's `te_ap_quota_months` 2, `te_ap_quota_before` 281, `te_ap_automated` 0.

**Verdict: OK.** The engine itself moves every building off the methods Human Labor Quotas withdraws, within 11 days, so the law needs no scripted switch.

**A4's end:** `selfchecks` flushed, three rows, all OK, `broken: []`. `stop`: `outcome: restored`, `held: false`, `overlay_kept: false`, `playset_restored: true`.

## Item 7. A frozen treaty article keeps its modifier?

**Ran:** session `20261218T213300Z` (`/mnt/d/vic3_qa_backups/runs/20261218T213300Z`), `start --as BYZ --save te_qa_copy_rom2062_20261218 --playset current --unresponsive-s 120`, launched 21:33:12Z, loaded 21:35:24Z; one `read` at 21:35:35Z with the game paused on 27 February 2062 (`TE_QA read country=BYZ date=February 27, 2062`); `stop` at 21:36:12Z. The save is a copy of the owner's `politeia of the romans_2062_02_27.v3`, `cmp`-identical, made before the session.

**The treaty.** Read offline from the save (the first report's decode, `/mnt/d/vic3te-data/evidence-2026-12-18/decol/data/rom_20620227.json`): treaty 167772168 between BYZ and BHA holds BYZ→BHA `crisis_resolution`, BHA→BYZ `trade_privilege` and BHA→BYZ `currency_peg`, and its frozen-by list (key `0x60d6`) names BHA. Five other crisis resolutions of BYZ's, to GBR, ZHO, UNA, AFU and POL, sit in treaties with no frozen-by list. No trigger reads a freeze (1.15.3's `triggers.log` has none for treaty or article scope), so the save is the only witness that the treaty is frozen.

`crisis_resolution`'s `target_modifier` (`common/treaty_articles/extra_treaty_articles.txt`) gives `country_legitimacy_min_add = 40`, `political_movement_radicalism_from_enactment_disapproval_mult = -0.5` and `country_liberty_desire_add = -0.1`. The only other sources of the legitimacy line are three power-bloc principles at 20 or 25.

| Read | Answer |
|---|---|
| `c:BHA.modifier:country_legitimacy_min_add` | 0 |
| `c:BHA.modifier:political_movement_radicalism_from_enactment_disapproval_mult` | 0.1 |
| `c:BHA.modifier:country_liberty_desire_add` | 0.04906 |
| `c:GBR.modifier:country_legitimacy_min_add` | 40 |
| `c:ZHO.modifier:country_legitimacy_min_add` | 40 |
| `c:UNA.modifier:country_legitimacy_min_add` | 40 |
| `c:AFU.modifier:country_legitimacy_min_add` | 40 |
| `c:POL.modifier:country_legitimacy_min_add` | 40 |
| `c:GBR.modifier:political_movement_radicalism_from_enactment_disapproval_mult` | -0.35 |
| `c:ZHO.modifier:political_movement_radicalism_from_enactment_disapproval_mult` | -0.44 |
| `c:BRZ.modifier:country_legitimacy_min_add` (no crisis resolution) | 0 |

**Verdict: a frozen article's modifier does not apply.** Every target of an unfrozen crisis resolution reads its 40, and the target of the frozen one reads 0, like a country with none. The radicalism line agrees: GBR and ZHO carry the article's −0.5 under their other sources, BHA is at +0.1 with no −0.5 in it. So a freeze switches off the article's modifier, not only its obligations: a country that freezes a crisis resolution loses the legitimacy floor while the freeze lasts. Read beside the first report's B5 (a freeze has no time limit; some last decades), a frozen treaty can sit for decades with its articles' modifiers off on the frozen side. One article and one save: whether the source side's modifier goes too, and whether both sides' go when one freezes, are not read here (`crisis_resolution` has no `source_modifier`).

**Also read in that run**: its `error.log` (16,161 lines) holds the engine's pass of variables "used but never set" (3,890 lines), and no line names `ch_cultural_institutes_on`; no line names `ch_world_event_sguis.txt` either (no panel was opened). See item 3.

**End:** `stop`: `outcome: restored`, `held: false`, `overlay_kept: false`, `playset_restored: true` (51 files put back, none removed). `doctor` afterwards: ok, no problems; no Victoria 3 process.

## Issues filed

| Issue | What |
|---|---|
| #2758 | game_qa: the tick settle passes while a tick runs; `advance`'s date read still meets running ticks on the 2008 save (the half of #2738 that #2748 didn't cover) |
| #2759 | Cultural Hegemony: `ch_sp_picker` self-check BROKEN in its first game; the line gives no counts |
| #2760 | Build Works: `pa_works_hq_input` BROKEN twice, but other buyers' month (−236, −132) swamps the input it tests (18) |

## Harness copies left in `save games/`

`te_qa_copy_peu2008_20261218.v3` (72 MB), `te_qa_copy_ott1952_20261218.v3` (61 MB) and `te_qa_copy_rom2062_20261218.v3` (65 MB) from this session, and `te_qa_copy_dar2009_20261218.v3` (74 MB) from the first. Each is a copy of an owner's save that the harness loaded in its place; none of the owner's saves was loaded or changed. They can be deleted.

## Appendix: the setups

Each is an effect body the harness runs in the played country's scope (`run-setup NAME`). Verbatim.

<details><summary><code>cm_watch</code> (A, A2, A3)</summary>

```
# #1787 watch (PR 2750): for Peru and three AI countries the 2008 save shows
# stalled or the first report listed, log one line: construction points
# (modifier:country_construction_add), queued constructions, Construction
# Sites and how many have workers, and whether the capital has one. Writes only
# qa_cm_* variables on those countries.

c:PEU ?= {
	save_scope_as = qa_cm_peu
	set_variable = { name = qa_cm_points value = modifier:country_construction_add }
	set_variable = { name = qa_cm_queue value = num_queued_constructions }
	set_variable = { name = qa_cm_sites value = 0 }
	set_variable = { name = qa_cm_staffed value = 0 }
	set_variable = { name = qa_cm_cap_site value = 0 }
	set_variable = { name = qa_cm_cap_staffed value = 0 }
	every_scope_state = {
		every_scope_building = {
			limit = { is_building_type = te_construction_market_site }
			scope:qa_cm_peu = { change_variable = { name = qa_cm_sites add = 1 } }
			if = {
				limit = { occupancy > 0 }
				scope:qa_cm_peu = { change_variable = { name = qa_cm_staffed add = 1 } }
			}
		}
	}
	capital = {
		every_scope_building = {
			limit = { is_building_type = te_construction_market_site }
			scope:qa_cm_peu = { set_variable = { name = qa_cm_cap_site value = 1 } }
			if = {
				limit = { occupancy > 0 }
				scope:qa_cm_peu = { set_variable = { name = qa_cm_cap_staffed value = 1 } }
			}
		}
	}
	debug_log = "QA_EVIDENCE cm country=[THIS.GetCountry.GetTagName] name=[THIS.GetCountry.GetNameNoFormatting] points=[THIS.Var('qa_cm_points').GetValue|2] queued=[THIS.Var('qa_cm_queue').GetValue|0] sites=[THIS.Var('qa_cm_sites').GetValue|0] staffed=[THIS.Var('qa_cm_staffed').GetValue|0] capital_site=[THIS.Var('qa_cm_cap_site').GetValue|0] capital_staffed=[THIS.Var('qa_cm_cap_staffed').GetValue|0] date=[TimeKeeper.GetCurrentDate.GetString]"
}

c:ATL ?= {
	save_scope_as = qa_cm_atl
	set_variable = { name = qa_cm_points value = modifier:country_construction_add }
	set_variable = { name = qa_cm_queue value = num_queued_constructions }
	set_variable = { name = qa_cm_sites value = 0 }
	set_variable = { name = qa_cm_staffed value = 0 }
	set_variable = { name = qa_cm_cap_site value = 0 }
	set_variable = { name = qa_cm_cap_staffed value = 0 }
	every_scope_state = {
		every_scope_building = {
			limit = { is_building_type = te_construction_market_site }
			scope:qa_cm_atl = { change_variable = { name = qa_cm_sites add = 1 } }
			if = {
				limit = { occupancy > 0 }
				scope:qa_cm_atl = { change_variable = { name = qa_cm_staffed add = 1 } }
			}
		}
	}
	capital = {
		every_scope_building = {
			limit = { is_building_type = te_construction_market_site }
			scope:qa_cm_atl = { set_variable = { name = qa_cm_cap_site value = 1 } }
			if = {
				limit = { occupancy > 0 }
				scope:qa_cm_atl = { set_variable = { name = qa_cm_cap_staffed value = 1 } }
			}
		}
	}
	debug_log = "QA_EVIDENCE cm country=[THIS.GetCountry.GetTagName] name=[THIS.GetCountry.GetNameNoFormatting] points=[THIS.Var('qa_cm_points').GetValue|2] queued=[THIS.Var('qa_cm_queue').GetValue|0] sites=[THIS.Var('qa_cm_sites').GetValue|0] staffed=[THIS.Var('qa_cm_staffed').GetValue|0] capital_site=[THIS.Var('qa_cm_cap_site').GetValue|0] capital_staffed=[THIS.Var('qa_cm_cap_staffed').GetValue|0] date=[TimeKeeper.GetCurrentDate.GetString]"
}

c:NOR ?= {
	save_scope_as = qa_cm_nor
	set_variable = { name = qa_cm_points value = modifier:country_construction_add }
	set_variable = { name = qa_cm_queue value = num_queued_constructions }
	set_variable = { name = qa_cm_sites value = 0 }
	set_variable = { name = qa_cm_staffed value = 0 }
	set_variable = { name = qa_cm_cap_site value = 0 }
	set_variable = { name = qa_cm_cap_staffed value = 0 }
	every_scope_state = {
		every_scope_building = {
			limit = { is_building_type = te_construction_market_site }
			scope:qa_cm_nor = { change_variable = { name = qa_cm_sites add = 1 } }
			if = {
				limit = { occupancy > 0 }
				scope:qa_cm_nor = { change_variable = { name = qa_cm_staffed add = 1 } }
			}
		}
	}
	capital = {
		every_scope_building = {
			limit = { is_building_type = te_construction_market_site }
			scope:qa_cm_nor = { set_variable = { name = qa_cm_cap_site value = 1 } }
			if = {
				limit = { occupancy > 0 }
				scope:qa_cm_nor = { set_variable = { name = qa_cm_cap_staffed value = 1 } }
			}
		}
	}
	debug_log = "QA_EVIDENCE cm country=[THIS.GetCountry.GetTagName] name=[THIS.GetCountry.GetNameNoFormatting] points=[THIS.Var('qa_cm_points').GetValue|2] queued=[THIS.Var('qa_cm_queue').GetValue|0] sites=[THIS.Var('qa_cm_sites').GetValue|0] staffed=[THIS.Var('qa_cm_staffed').GetValue|0] capital_site=[THIS.Var('qa_cm_cap_site').GetValue|0] capital_staffed=[THIS.Var('qa_cm_cap_staffed').GetValue|0] date=[TimeKeeper.GetCurrentDate.GetString]"
}

c:D56 ?= {
	save_scope_as = qa_cm_d56
	set_variable = { name = qa_cm_points value = modifier:country_construction_add }
	set_variable = { name = qa_cm_queue value = num_queued_constructions }
	set_variable = { name = qa_cm_sites value = 0 }
	set_variable = { name = qa_cm_staffed value = 0 }
	set_variable = { name = qa_cm_cap_site value = 0 }
	set_variable = { name = qa_cm_cap_staffed value = 0 }
	every_scope_state = {
		every_scope_building = {
			limit = { is_building_type = te_construction_market_site }
			scope:qa_cm_d56 = { change_variable = { name = qa_cm_sites add = 1 } }
			if = {
				limit = { occupancy > 0 }
				scope:qa_cm_d56 = { change_variable = { name = qa_cm_staffed add = 1 } }
			}
		}
	}
	capital = {
		every_scope_building = {
			limit = { is_building_type = te_construction_market_site }
			scope:qa_cm_d56 = { set_variable = { name = qa_cm_cap_site value = 1 } }
			if = {
				limit = { occupancy > 0 }
				scope:qa_cm_d56 = { set_variable = { name = qa_cm_cap_staffed value = 1 } }
			}
		}
	}
	debug_log = "QA_EVIDENCE cm country=[THIS.GetCountry.GetTagName] name=[THIS.GetCountry.GetNameNoFormatting] points=[THIS.Var('qa_cm_points').GetValue|2] queued=[THIS.Var('qa_cm_queue').GetValue|0] sites=[THIS.Var('qa_cm_sites').GetValue|0] staffed=[THIS.Var('qa_cm_staffed').GetValue|0] capital_site=[THIS.Var('qa_cm_cap_site').GetValue|0] capital_staffed=[THIS.Var('qa_cm_cap_staffed').GetValue|0] date=[TimeKeeper.GetCurrentDate.GetString]"
}
```

</details>

<details><summary><code>zz_sched</code> (A2, A3)</summary>

```
# Queue cm_watch (te_qa.10 in this session: the setups' events are numbered in
# name order from te_qa.10) at +7, +14, +21, +28 and +35 days, so the weekly
# construction lines log while time passes, with nothing typed.
trigger_event = { id = te_qa.10 days = 7 }
trigger_event = { id = te_qa.10 days = 14 }
trigger_event = { id = te_qa.10 days = 21 }
trigger_event = { id = te_qa.10 days = 28 }
trigger_event = { id = te_qa.10 days = 35 }
debug_log = "QA_EVIDENCE sched queued date=[TimeKeeper.GetCurrentDate.GetString]"
```

</details>

<details><summary><code>rearm</code> (A to A4)</summary>

```
# Re-arm three once-a-game self-checks whose markers the save holds:
# nd_icbm_force_sum, nd_reach_state_adjacency (weekly nuclear pulse) and
# automation_quotas (monthly automation pulse).
remove_global_variable = nd_icbm_force_sum_done
remove_global_variable = nd_reach_state_adj_check_done
remove_global_variable = te_ap_quota_checked
debug_log = "QA_EVIDENCE rearm done date=[TimeKeeper.GetCurrentDate.GetString]"
```

</details>

<details><summary><code>quotas</code> (A to A4)</summary>

```
# Human Labor Quotas on Brazil and Japan, so automation_quotas can arm: it reads
# the first country that held Quotas for two monthly pulses after running
# automated levels.
c:BRZ ?= {
	activate_law = law_type:law_human_labor_quotas
	set_variable = qa_quotas_target
	debug_log = "QA_EVIDENCE quotas country=[THIS.GetCountry.GetTagName] automated=[THIS.Var('te_ap_automated').GetValue|0] date=[TimeKeeper.GetCurrentDate.GetString]"
}
c:JAP ?= {
	activate_law = law_type:law_human_labor_quotas
	set_variable = qa_quotas_target
	debug_log = "QA_EVIDENCE quotas country=[THIS.GetCountry.GetTagName] automated=[THIS.Var('te_ap_automated').GetValue|0] date=[TimeKeeper.GetCurrentDate.GetString]"
}
```

</details>

<details><summary><code>dar_hold</code> (A3, A4)</summary>

```
# The played country's own law (Freedom of Conscience, under way since
# 2008.7.18) passes about 19-25 December, and its "We now have" window was up
# each time advance lost its pause there (sessions 20261218T213640Z and
# 20261218T214658Z). End that enactment so the window never opens; nothing
# else changes.
if = {
	limit = { enacting_any_law = yes }
	cancel_enactment = yes
	debug_log = "QA_EVIDENCE dar_hold cancelled country=[THIS.GetCountry.GetTagName] date=[TimeKeeper.GetCurrentDate.GetString]"
}
else = {
	debug_log = "QA_EVIDENCE dar_hold nothing_enacting country=[THIS.GetCountry.GetTagName]"
}
```

</details>

<details><summary><code>rsa_probe</code> (A)</summary>

```
# Which armed countries without ICBMs (the ones whose weekly reach build runs
# nd_reach_state_adjacency_self_check) have a test pair? Logs one line each;
# changes nothing the game reads.
every_country = {
	limit = {
		nd_is_armed = yes
		NOT = { nd_fields_icbms = yes }
	}
	save_scope_as = nd_reach_self
	if = {
		limit = { any_country = { nd_reach_state_adj_check_pair = yes } }
		debug_log = "QA_EVIDENCE rsa_probe weekly_candidate=[THIS.GetCountry.GetTagName] pair=yes"
	}
	else = {
		debug_log = "QA_EVIDENCE rsa_probe weekly_candidate=[THIS.GetCountry.GetTagName] pair=no"
	}
}
debug_log = "QA_EVIDENCE rsa_probe done date=[TimeKeeper.GetCurrentDate.GetString]"
```

</details>

<details><summary><code>icbm_step</code> (A4)</summary>

```
# Fallback for nd_icbm_force_sum, only if three weekly pulses can't pass: run
# the check's own weekly step (nd_icbm_force_selfcheck, called from
# je_nuclear_program's weekly pulse) four times in a row in each country that
# fields ICBMs, so the third count in a row logs the verdict. It reads the same
# modifier: sums the pulse would; only the 14 days of declaration lag are
# skipped, and the forces in this save were declared years ago.
every_country = {
	limit = { nd_fields_icbms = yes }
	nd_icbm_force_selfcheck = yes
	nd_icbm_force_selfcheck = yes
	nd_icbm_force_selfcheck = yes
	nd_icbm_force_selfcheck = yes
}
debug_log = "QA_EVIDENCE icbm_step done date=[TimeKeeper.GetCurrentDate.GetString]"
```

</details>

<details><summary><code>rsa_direct</code> (A4)</summary>

```
# Fallback only, if no armed country without ICBMs has a test pair: run the
# check itself in the first armed country (ICBMs or not) that has one. The
# check sets its done flag at its first verdict, so later countries skip.
every_country = {
	limit = { nd_is_armed = yes }
	save_scope_as = nd_reach_self
	if = {
		limit = {
			NOT = { has_global_variable = nd_reach_state_adj_check_done }
			any_country = { nd_reach_state_adj_check_pair = yes }
		}
		debug_log = "QA_EVIDENCE rsa_direct country=[THIS.GetCountry.GetTagName]"
		nd_reach_state_adjacency_self_check = yes
	}
}
debug_log = "QA_EVIDENCE rsa_direct done date=[TimeKeeper.GetCurrentDate.GetString]"
```

</details>

<details><summary><code>quota_step</code> (A4)</summary>

```
# Fallback for automation_quotas, only if two monthly pulses can't pass: run
# the automation pulse's monthly effect (te_ap_monthly_update, which ends in
# te_ap_quotas_selfcheck) twice in Brazil and Japan. The count of automated
# levels is read live (te_ap_automated_levels), so the verdict rests on what
# the engine has done to the buildings since the law; only the month between
# the two counts is skipped.
c:BRZ ?= {
	te_ap_monthly_update = yes
	te_ap_monthly_update = yes
}
c:JAP ?= {
	te_ap_monthly_update = yes
	te_ap_monthly_update = yes
}
debug_log = "QA_EVIDENCE quota_step done date=[TimeKeeper.GetCurrentDate.GetString]"
```

</details>

<details><summary><code>jud_rearm</code> (B1, B2)</summary>

```
# Item 14: the judiciary_law_type_variable self-check already logged once in
# this campaign (OK, Guatemala, the owner's log of 2026-12-18), so clear its
# once-a-game flag; te_jud_open_challenge logs it again.
remove_global_variable = te_jud_selfcheck_law_type_done
debug_log = "QA_EVIDENCE jud_rearm done date=[TimeKeeper.GetCurrentDate.GetString]"
```

</details>

<details><summary><code>jud_cap</code> (B1, B2)</summary>

```
# Item 14, only if the played country's override capacity reads below 0
# (Forceful Legislation's trigger needs 0 or more): two units of the mod's
# +1 capacity modifier, for 60 days.
add_modifier = { name = te_jud_algorithmic_capture multiplier = 2 days = 60 }
debug_log = "QA_EVIDENCE jud_cap country=[THIS.GetCountry.GetTagName] date=[TimeKeeper.GetCurrentDate.GetString]"
```

</details>

<details><summary><code>jud_pass</code> (B1, B2)</summary>

```
# Judiciary item 15, run as the country that took Forceful Legislation's
# Expedite: the forced law passes (activate_law of the law under way, the
# type te_jud_open_challenge stored), so the next monthly pulse can file the
# case. Logs what it did.
var:te_jud_challenge_law ?= { save_scope_as = qa_forced_type }
if = {
	limit = { exists = scope:qa_forced_type }
	activate_law = scope:qa_forced_type
	debug_log = "QA_EVIDENCE jud_pass country=[THIS.GetCountry.GetTagName] activated date=[TimeKeeper.GetCurrentDate.GetString]"
}
else = {
	debug_log = "QA_EVIDENCE jud_pass country=[THIS.GetCountry.GetTagName] no_challenge_law"
}
```

</details>

<details><summary><code>hab_attach</code> (B1)</summary>

```
# Judiciary item 20 (habeas corpus lapses at peace). Two countries at war,
# each with an Armed Forces group and a court that can host the Suspension of
# Habeas Corpus (Statutory Courts or Constitutional Review), take the
# amendment. The first is chosen with a single enemy across its wars, so that
# hab_peace can end its war by annexing that enemy; the second stays at war as
# the control.
random_country = {
	limit = {
		is_at_war = yes
		exists = ig:ig_armed_forces
		OR = {
			has_law = law_type:law_statutory_courts
			has_law = law_type:law_constitutional_review
		}
		any_enemy_in_war = { count >= 1 }
		NOT = { any_enemy_in_war = { count >= 2 } }
		NOT = { this = root }
	}
	save_scope_as = qa_hab_war
	set_variable = qa_hab_war_target
	active_law:lawgroup_judiciary = {
		add_amendment = {
			type = amendment_habeas_corpus_suspension
			sponsor = PREV.ig:ig_armed_forces
			cooldown = 0
		}
	}
	random_enemy_in_war = {
		set_variable = qa_hab_enemy_target
		debug_log = "QA_EVIDENCE habeas enemy=[THIS.GetCountry.GetTagName] name=[THIS.GetCountry.GetNameNoFormatting]"
	}
	debug_log = "QA_EVIDENCE habeas war=[THIS.GetCountry.GetTagName] name=[THIS.GetCountry.GetNameNoFormatting] date=[TimeKeeper.GetCurrentDate.GetString]"
}
random_country = {
	limit = {
		is_at_war = yes
		exists = ig:ig_armed_forces
		OR = {
			has_law = law_type:law_statutory_courts
			has_law = law_type:law_constitutional_review
		}
		NOT = { has_variable = qa_hab_war_target }
		NOT = { has_variable = qa_hab_enemy_target }
		NOT = { this = root }
	}
	set_variable = qa_hab_control_target
	active_law:lawgroup_judiciary = {
		add_amendment = {
			type = amendment_habeas_corpus_suspension
			sponsor = PREV.ig:ig_armed_forces
			cooldown = 0
		}
	}
	debug_log = "QA_EVIDENCE habeas control=[THIS.GetCountry.GetTagName] name=[THIS.GetCountry.GetNameNoFormatting] date=[TimeKeeper.GetCurrentDate.GetString]"
}
```

</details>

<details><summary><code>hab_law</code> (B2, B3)</summary>

```
# Judiciary item 20, step 1. No country at war with a single enemy holds a
# court law that can carry the Suspension of Habeas Corpus in the 1952 save
# (read 2026-12-18), so mark one at war with one enemy and an Armed Forces
# group, give it Statutory Courts if it has neither court law, and mark its
# enemy for hab_peace. The amendment goes on in hab_attach2, run after this so
# the new law is in force first.
random_country = {
	limit = {
		is_at_war = yes
		exists = ig:ig_armed_forces
		any_enemy_in_war = { count >= 1 }
		NOT = { any_enemy_in_war = { count >= 2 } }
		NOT = { this = root }
	}
	set_variable = qa_hab_war_target
	if = {
		limit = {
			NOT = { has_law = law_type:law_statutory_courts }
			NOT = { has_law = law_type:law_constitutional_review }
		}
		activate_law = law_type:law_statutory_courts
		debug_log = "QA_EVIDENCE hab_law gave_statutory_courts country=[THIS.GetCountry.GetTagName]"
	}
	random_enemy_in_war = {
		set_variable = qa_hab_enemy_target
		debug_log = "QA_EVIDENCE hab_law enemy=[THIS.GetCountry.GetTagName] name=[THIS.GetCountry.GetNameNoFormatting]"
	}
	debug_log = "QA_EVIDENCE hab_law war=[THIS.GetCountry.GetTagName] name=[THIS.GetCountry.GetNameNoFormatting] date=[TimeKeeper.GetCurrentDate.GetString]"
}
```

</details>

<details><summary><code>hab_attach2</code> (B2)</summary>

```
# Judiciary item 20, step 2: the Suspension of Habeas Corpus for the country
# hab_law marked, and for a control that stays at war (a country at war with
# a court law that can carry it, not the marked pair).
random_country = {
	limit = { has_variable = qa_hab_war_target }
	active_law:lawgroup_judiciary = {
		add_amendment = {
			type = amendment_habeas_corpus_suspension
			sponsor = PREV.ig:ig_armed_forces
			cooldown = 0
		}
	}
	debug_log = "QA_EVIDENCE hab_attach2 war=[THIS.GetCountry.GetTagName] date=[TimeKeeper.GetCurrentDate.GetString]"
}
random_country = {
	limit = {
		is_at_war = yes
		exists = ig:ig_armed_forces
		OR = {
			has_law = law_type:law_statutory_courts
			has_law = law_type:law_constitutional_review
		}
		NOT = { has_variable = qa_hab_war_target }
		NOT = { has_variable = qa_hab_enemy_target }
		NOT = { this = root }
	}
	set_variable = qa_hab_control_target
	active_law:lawgroup_judiciary = {
		add_amendment = {
			type = amendment_habeas_corpus_suspension
			sponsor = PREV.ig:ig_armed_forces
			cooldown = 0
		}
	}
	debug_log = "QA_EVIDENCE hab_attach2 control=[THIS.GetCountry.GetTagName] name=[THIS.GetCountry.GetNameNoFormatting] date=[TimeKeeper.GetCurrentDate.GetString]"
}
```

</details>

<details><summary><code>hab_attach3</code> (B3)</summary>

```
# Judiciary item 20, step 2 (third form). The Suspension of Habeas Corpus for
# the country hab_law marked (to be played by the session, so no AI revokes
# it), and for an AI control at war whose government has no interest group
# against Secret Police, so the amendment's ai_will_revoke doesn't hold
# (session 20261218T221612Z: an AI control without this lost it at war).
random_country = {
	limit = { has_variable = qa_hab_war_target }
	active_law:lawgroup_judiciary = {
		add_amendment = {
			type = amendment_habeas_corpus_suspension
			sponsor = PREV.ig:ig_armed_forces
			cooldown = 0
		}
	}
	debug_log = "QA_EVIDENCE hab_attach3 war=[THIS.GetCountry.GetTagName] date=[TimeKeeper.GetCurrentDate.GetString]"
}
random_country = {
	limit = {
		is_at_war = yes
		exists = ig:ig_armed_forces
		OR = {
			has_law = law_type:law_statutory_courts
			has_law = law_type:law_constitutional_review
		}
		NOT = {
			any_interest_group = {
				is_in_government = yes
				law_stance = {
					law = law_type:law_secret_police
					value < neutral
				}
			}
		}
		NOT = { has_variable = qa_hab_war_target }
		NOT = { has_variable = qa_hab_enemy_target }
		NOT = { this = root }
	}
	set_variable = qa_hab_control_target
	active_law:lawgroup_judiciary = {
		add_amendment = {
			type = amendment_habeas_corpus_suspension
			sponsor = PREV.ig:ig_armed_forces
			cooldown = 0
		}
	}
	debug_log = "QA_EVIDENCE hab_attach3 control=[THIS.GetCountry.GetTagName] name=[THIS.GetCountry.GetNameNoFormatting] date=[TimeKeeper.GetCurrentDate.GetString]"
}
```

</details>

<details><summary><code>hab_peace</code> (B2, B3)</summary>

```
# Judiciary item 20: end the first country's war by annexing its only enemy,
# so it is at peace; the monthly amendment upkeep should then lift the
# Suspension of Habeas Corpus within a month.
random_country = {
	limit = { has_variable = qa_hab_war_target }
	random_country = {
		limit = { has_variable = qa_hab_enemy_target }
		save_scope_as = qa_hab_enemy
	}
	if = {
		limit = { exists = scope:qa_hab_enemy }
		annex = scope:qa_hab_enemy
		debug_log = "QA_EVIDENCE habeas peace_by_annex country=[THIS.GetCountry.GetTagName] date=[TimeKeeper.GetCurrentDate.GetString]"
	}
	else = {
		debug_log = "QA_EVIDENCE habeas peace_by_annex no_enemy country=[THIS.GetCountry.GetTagName]"
	}
}
```

</details>

<details><summary><code>hab_status</code> (B1 to B3)</summary>

```
# Item 20: for each country hab_attach marked, log whether it is at war and
# whether its court law holds the Suspension of Habeas Corpus.
every_country = {
	limit = {
		OR = {
			has_variable = qa_hab_war_target
			has_variable = qa_hab_control_target
			has_variable = qa_hab_enemy_target
		}
	}
	if = {
		limit = { active_law:lawgroup_judiciary ?= { has_amendment = amendment_type:amendment_habeas_corpus_suspension } }
		if = {
			limit = { is_at_war = yes }
			debug_log = "QA_EVIDENCE hab_status country=[THIS.GetCountry.GetTagName] at_war=1 habeas=1 date=[TimeKeeper.GetCurrentDate.GetString]"
		}
		else = {
			debug_log = "QA_EVIDENCE hab_status country=[THIS.GetCountry.GetTagName] at_war=0 habeas=1 date=[TimeKeeper.GetCurrentDate.GetString]"
		}
	}
	else = {
		if = {
			limit = { is_at_war = yes }
			debug_log = "QA_EVIDENCE hab_status country=[THIS.GetCountry.GetTagName] at_war=1 habeas=0 date=[TimeKeeper.GetCurrentDate.GetString]"
		}
		else = {
			debug_log = "QA_EVIDENCE hab_status country=[THIS.GetCountry.GetTagName] at_war=0 habeas=0 date=[TimeKeeper.GetCurrentDate.GetString]"
		}
	}
}
debug_log = "QA_EVIDENCE hab_status done"
```

</details>
