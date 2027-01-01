# Covert Warfare play-test checklist: watching, backlash, Counterintelligence Support

What the next play-test should look at for the 2026-10-16 covert work (spec
`docs/superpowers/archive/specs/2026-10-16-covert-counterintel-backlash-design.md`). In-game checks do not gate a merge
(CLAUDE.md, "In-game checks: self-checks and the play-test list"): the branch landed on the offline gate, and these are
the things only the game can show. Strike a fixed item through with the commit that fixed it.

## How to run

- **Deploy** per CLAUDE.md, "Play-testing unmerged work" (or from `main`).
- **Console harness:** `event te_debug_covert.7` (a: every foreign operation against us is caught now; b: expose every
  watched operation; c: relations +60 with every country running operations against us, so their catches count as
  spying on a friend; d: start Counterintelligence Support from us on a friend without a protector, six months in). The older harness events still
  work: `te_debug_covert.1` forces a detection.
- **Logs.** Read `debug.log`, not `error.log`. Search `TE_SELF_CHECK` for the self-checks below.

## Self-checks

| Line | Means | Fallback if BROKEN |
|---|---|---|
| `TE_SELF_CHECK OK covert_catch_decision` | A caught operation's saved scope reached the defender's decision event (`covert_warfare.3`), attacker to defender. | At the roll, write the attacker and type code on the target as variables and look the operation up in `.3`'s `immediate` (one decision open per target at a time). |
| `TE_SELF_CHECK BROKEN covert_catch_decision` | `.3` never ran for a pending catch; the operation was released for the next roll. | As above. |
| `TE_SELF_CHECK OK covert_watch_expose` | An exposure of a watched operation reached the attacker's `covert_warfare.1`, defender to attacker. **First verdict: OK, 2026-11-17**, in the owner's 1.15.1 game (a 1929 save, launch of 14:46), 1 June 1952: `attacker=SWE` | — |
| `TE_SELF_CHECK BROKEN covert_watch_expose` | An ordered exposure was sent but `.1` never ran. | `covert_watch_expose_record` flags the operation (`iw_expose_requested`), and the attacker's own monthly pass finds it and calls `covert_exposure_fire`. |
| `TE_SELF_CHECK OK covert_can_research_current` **OK 2026-12-16** (the QA harness, fixture b31d8d0e047e, run 20261216T091945Z, January 2, 1836: `held=40 can_research=40`; OK in all 22 runs that read it, 16 fixtures since 2026-12-11) | `can_research` held for every country's current production or military research whose prerequisites it holds (`held=` countries, `can_research=` of them). Logged on the first monthly pulse with a sample. | — |
| `TE_SELF_CHECK BROKEN covert_can_research_current` | `can_research` failed for some current research with its prerequisites held. | Keep the prerequisite lines in covert tech theft (as built); delete the check. |
| `TE_SELF_CHECK OK covert_can_research_stranded` | `can_research` failed for every current research missing a prerequisite. Logged only in a save with such a country (the Byzantium 2013 autosaves: LIB, UNA); a fresh game logs nothing. With `current` also OK: generate `can_research` in place of the prerequisite lines and delete the check (`te_covert_tech_selfcheck_on_actions.txt` says how). | — |
| `TE_SELF_CHECK BROKEN covert_can_research_stranded` | `can_research` held for current research missing a prerequisite, so it doesn't check prerequisites. | Keep the prerequisite lines; delete the check. |
| `TE_SELF_CHECK BROKEN covert_exposure_lock` | A `.1`'s copies (`iw_burned_type_code` and siblings) outlived five monthly passes, longer than the event can stay open, so its `after` never ran; the watchdog has released the lock. Expected only after a revolution won while that `.1` was open. | Without a revolution behind it, `.1` closed without running `after`: remove the copies and the lock in each option as well. |

## Watching a caught operation

| Check | Expect | If it fails |
|---|---|---|
| **AI defenders.** Observer run. | AIs hold `iw_known_ops` records and expose most within months; none watches forever (25% a month once its network reaches 75). | |
| **AI funding in bureaucracy (2026-12-31).** Observer run, a year or more, 1970 or later. | AI great powers still hold funding 3 and majors 2, with no new bureaucracy shortage, and launch operations. | Levels sit at 1, or drop: the `TE_COVERT_FUNDING short_of_bureaucracy` lines in `debug.log` give the level before, wanted and staffed, the spare bureaucracy and what a level costs. If spare bureaucracy never covers a level, lower `covert_bur_home_share`. A drop without a line has another cause (default, borrowing, no rival left). In the 2026 game of 2026-12-31, before the lines, six of seven great powers held 3 or more all year; Germany fell to 1 on July 1 and August 1. |
| **Revolution.** A watching government is overthrown. | Its records are lost; a month later the operation can be caught again (`iw_known` cleared). | |
## Domestic backlash

| Check | Expect | If it fails |
|---|---|---|
| **AI.** Observer run. | AIs don't launch the six formerly blocked operations against friends; they still spy on friends with espionage and pay when caught. | |

## Counterintelligence Support

| Check | Expect | If it fails |
|---|---|---|
| **Launch toast on a hostile operation.** An AI launches an operation against a player. | Unknown, a question from before this branch: every covert action defines an `_action_notification_desc` addressed to its target. If the target gets a toast naming the initiator, targets learn of every launch by name, which undercuts detection as a whole, and the guide's detection section needs a sentence. The Notification row above is the same mechanism. | Nothing to fix in this branch. The fix is modelling operations without pacts (spec § D, option 3). |
| **Protector mark survives.** One month after launch. | The ally still carries `iw_cis_protector`; a third country's launch there is still refused. | If the mark vanishes while the operation runs, `is_initiator = yes` reads the other way: walk the pacts from the protector instead (`any_scope_diplomatic_pact = { is_diplomatic_action_type = covert_counterintel_support_action first_country = <protector> … }`). |
| **Stale mark.** Annex the protector, or remove the pact by console. | Within a month the mark is gone and a new protector can launch. | |
| **AI.** Observer run, a bloc leader or overlord with a weaker friend. | It proposes at most one and keeps it at priority 1. A peaceful AI below major power with no rivals never funds a service, so never launches it (majors and great powers hold funding since #2406). | |

## Standing order and follow-ups (2026-11-04)

The follow-up to an exposure is chosen in A Foreign Operation Uncovered, and the
Counterintelligence section's standing order can settle a catch with no event
(`covert_warfare.md` § Standing order and follow-ups). No self-check: every link
reuses one proven above (the roll's saved scopes reaching the target, the lock,
notices naming saved scopes). `te_debug_covert.7` option a catches every foreign
operation against us now.

| Check | Expect | If it fails |
|---|---|---|
| **The expulsion's networks** (#448, #798). Run a network inside the attacker, note our network's strength under Agent Networks (and theirs inside us, from the attacker's side: switch to it before and after), then expel their diplomats, from this event or from Foreign Interference Detected (`covert_warfare.2` c). | Their network inside us falls by 25 (or is gone at the next monthly pass if that empties it), and ours inside them falls by 25 too. | No change: `covert_net_expel`'s `random_in_list` found no network for the target (`var:iw_target ?= $TARGET$`). |

## Harness run, 2026-11-11 (1.15.1)

Run through `python3 -m game_qa` on a fresh 1836 game; figures and run folders in `docs/testing/game-qa-results-2026-11-11.md`.

`covert_can_research_current` OK (`held=75 can_research=75`).

## Detection: the target's funding counts, efficiency as a lead (#2397, 2026-12-04)

An operation's Detection Risk now adds the target's own funding (the operator's stealth table read at the target's
level, times `covert_ops_defender_funding_share`, 0.5 since the owner's call of 2026-12-04:
`covert_target_funding_counter`, +1.5 / +4 / +6.5 / +9.5 at levels 2-5), and covert efficiency counts as our lead
over the target's (`covert_detection_efficiency_factor` = 1 - (ours - theirs), 0.2 to 1.5). Offline:
`test_covert_detection_counter.py` runs the script values and holds the row's lines to the chance. The figures are
refreshed at the monthly pulse and on every funding or priority click. Since 2026-12-05 matched funding cancels and
only the target's lead counts at half (next section); the figures below are as they now stand.

| Check | Expect | If it fails |
|---|---|---|
| **The AI's weight.** A late save or an observer run with a player, or an AI, at funding 5 and AI rivals at 3 or less. Count the AI's launches against that country, or the months from an exposure to the next launch against it. | Launches against a service two or more levels better funded about a fifth as often as against others: the odd attempt, not one a month. About a fifth of AI countries hold `iw_ai_dares_outspent` in any save (`save_country_probe.py --var iw_ai_dares_outspent`); **seen 2026-12-04**, a month into the copy of the November 2029 save: 10 to 19 AI countries held it, of the 60 to 119 with a covert funding level (bracketed by `any_country … count >= N` reads). The launches themselves were not counted. A player at 5 with three AI great-power rivals at 3 sees about 1 to 3 catches a year (3 to 5 without the weight); with three AIs at 1, about 1 to 5 (4 to 10 without). An operation already running when its target outspends it is left to run. | No AI holds the variable: the roll's `random = { chance = covert_ai_outspent_roll_pct }` read 0. Every AI holds it: it read 100, and the weight is off. |
| **AI Tradecraft and infamy over a decade.** An observer run through the 2020s; read AI Tradecraft (`iw_tradecraft`) and infamy every few years. | Between equal great powers at 3 an operation is caught near 12 to 14 % a month since matched funding cancels (8 to 10 % at the flat half), where one moderate operation averages about 22 to 40 Tradecraft (60 to 70 at the flat half); against targets at funding 0 or 1 near 13 %, about 27 (a mild one about 73). Great powers' infamy from exposures stays below the decay. | Tradecraft collapsing to 0 for most AIs: the lever is the moderate burn loss (6, `covert_tradecraft_burn_loss`), not the detection shares. |

## The funding hold (PR #2405's review, 2026-12-04)

A raise in covert funding is paid for at least `covert_funding_hold_days` (30): each raise stamps its level with the
day (`iw_funding_raised_<N>`, holding `game_date`), and upkeep is charged at the higher of the level and the highest
one raised to within the hold. Offline: `test_covert_funding_hold.py` runs the steppers' effects day by day. In
game, **verified 2026-12-04** (a harness session on a copy of the owner's November 2029 save, as Byzantium, the
steppers' own effects run from a setup): a raise from 3 to 4 set `iw_funding_raised_4` to 740913 (`game_date` as a
day count), `covert_funding_held_level` and `covert_funding_charged_level` read 4 and `covert_funding_hold_days_left`
30; after a cut to 2 the charged level stayed 4; 35 days later the stamp was gone and the charged level read 2. So
`value = game_date` with `days = <a bare script value>` on one `set_variable` works, and the engine's timer runs out.
Still unverified: the Budget's expense line, and the two figures the hovers print.

| Check | Expect | If it fails |
|---|---|---|
| **A toggle saves nothing.** As a player at funding 1, step to 5 on the 30th of a month and back to 1 on the 2nd. Read the Budget's covert expense each week. | The expense stays at level 5's for 30 days from the raise, then falls to level 1's. Under the stepper a line reads "Our upkeep stays at level 5 for N more days, because funding was raised to that level within the last 30 days", N counting down to 1, then the line goes. | The expense falls at once: no stamp (`save_country_probe.py --var iw_funding_raised` shows none) or the held level reads 0. It never falls: the stamp's date compares wrong. |

## The AI's funding floor (#2406)

Not gates. Design: `docs/systems/mod_systems/covert_warfare.md` § AI Funding Management, **The AI's counterintelligence floor**. Two checks only, both of things a player never sees (another country's funding level) and no log reports.

| Check | Expect | If it fails |
|---|---|---|
| **Levels at peace.** A late save played on two months; read `iw_funding_level` of the countries that hold the Covert Warfare entry (`scripts/analysis/save_country_probe.py --var iw_funding_level`). | Every solvent AI great power at 3 or more and every major power at 2 or more, rival or not; one with `iw_last_exposed_age` under 60 a level higher. Lesser countries at 0 or 1 unless they hold a peopled colony or run a nuclear programme (2). | A great power or major at 0 that is not in default or near bankruptcy: the floor's limit in `je_covert_warfare`'s pulse. |
| **A decade of it.** An observer run through the 2020s; every few years read AI budgets, running operations and Tradecraft (`iw_tradecraft`). | No AI is pushed into borrowing by the upkeep (about 0.8 % of GDP a year for a great power at 3 with no operations, 0.5 % for a major at 2). More operators than before (unrivalled majors and great powers are funded, so can launch) and more exposures; Tradecraft does not collapse toward 0 across the AIs. | Deficits: lower `iw_ai_funding_floor_great_power` / `_major_power`. Tradecraft collapsing: `covert_tradecraft_burn_loss` (6). Too many operations: the operations' `evaluation_chance`. |

## Who holds an operation type's cap (#1436)

| Check | Expect | If it fails |
|---|---|---|
| **The list in the cap's line.** With Election Interference running in one country and a cap of 1, hover the same action on another. | Under "Room for another Election Interference operation, at most 1 of one type": "Already running against:" and the first country. With none running, no extra line. Nothing in `error.log` naming `covert_op_type_running_sgui`. Unproven: a scripted GUI's `ExecuteTooltip` drawn from a diplomatic action's `custom_tooltip`. | The logic can't be affected (only the text changed). Drop the `SelectLocalization( … )` from the twenty `covert_op_capacity_*_tt` keys, and put the same call in the Operations section of the covert panel, where `ExecuteTooltip` is proven. |
