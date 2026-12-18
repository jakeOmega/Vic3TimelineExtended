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
| `TE_SELF_CHECK OK covert_can_research_current` | `can_research` held for every country's current production or military research whose prerequisites it holds (`held=` countries, `can_research=` of them). Logged on the first monthly pulse with a sample. | — |
| `TE_SELF_CHECK BROKEN covert_can_research_current` | `can_research` failed for some current research with its prerequisites held. | Keep the prerequisite lines in covert tech theft (as built); delete the check. |
| `TE_SELF_CHECK OK covert_can_research_stranded` | `can_research` failed for every current research missing a prerequisite. Logged only in a save with such a country (the Byzantium 2013 autosaves: LIB, UNA); a fresh game logs nothing. With `current` also OK: generate `can_research` in place of the prerequisite lines and delete the check (`te_covert_tech_selfcheck_on_actions.txt` says how). | — |
| `TE_SELF_CHECK BROKEN covert_can_research_stranded` | `can_research` held for current research missing a prerequisite, so it doesn't check prerequisites. | Keep the prerequisite lines; delete the check. |
| `TE_SELF_CHECK BROKEN covert_exposure_lock` | A `.1`'s copies (`iw_burned_type_code` and siblings) outlived five monthly passes, longer than the event can stay open, so its `after` never ran; the watchdog has released the lock. Expected only after a revolution won while that `.1` was open. | Without a revolution behind it, `.1` closed without running `after`: remove the copies and the lock in each option as well. |

## Watching a caught operation

| Check | Expect | If it fails |
|---|---|---|
| **Catch reaches a player defender.** An AI's operation against a player with the Covert Warfare entry is caught (`te_debug_covert.7` a). | `covert_warfare.3` opens, naming the attacker and the operation; Expose is the default. | No event and a BROKEN line: take the fallback above. |
| **Let it run.** Choose it. | The attacker gets no event and its panel doesn't change. Our Agent Networks row inside the attacker appears that day and grows about 4 a month at priority 1 (more with Tradecraft), trend growing, not reaped. `.3.b`'s tooltip shows 4 and 8.0. | |
| **Expose from `.3`.** | `.1` opens on the attacker the same day; infamy, relations, Tradecraft loss and the backlash apply; `.2` reaches us (its 24-month cooldown permitting). | |
| **Lockout.** A second exposure of one attacker while its first `.1` is still open (a player attacker can leave it open for up to a month). | The second waits; `.3.a`'s tooltip shows the wait line; `.4` four days later exposes it if the first `.1` has been answered by then, otherwise the target's first monthly pass after the answer does; never two `.1` open on one attacker. | |
| **Slow answer / stall.** As a player attacker, leave a `.1` unanswered. | It opens itself at once (a one-month event), still names and burns the right operation when answered or when it expires to Acknowledge after a month; the lock holds only that long, so a stall skips at most one monthly detection roll per catch; no `TE_SELF_CHECK BROKEN covert_exposure_lock` line. | If the lock outlives the event, the watchdog's threshold (`covert_open_event_stale_passes`) is too high; if stalling is still worth it, decouple the roll from the lock (roll while locked and queue the catch). |
| **Several attackers exposed in one pass.** An AI defender exposes operations of two attackers in one monthly pass. | Each attacker's `.1` names its own operation. | If both name the same one, saved scopes bind late: fire one `.1` per effect and leave the rest ordered. |
| **AI defenders.** Observer run. | AIs hold `iw_known_ops` records and expose most within months; none watches forever (25% a month once its network reaches 75). | |
| **Stand-down.** The attacker stands a watched operation down. | The defender's record goes the same day. | |
| **Revolution.** A watching government is overthrown. | Its records are lost; a month later the operation can be caught again (`iw_known` cleared). | |
| **Pending watchdog.** `.3` answered or timed out. | No `iw_catch_pending` left; the operation can be caught again a month later; no BROKEN line. | |
| **Tooltip render.** Hover `.3`'s options. | No error.log lines (`Undefined event target iw_new_rec`, `iw_caught_op`). | |
| **`.2` wording after an exposure we ordered.** | Reads acceptably even though we had known for months. | Text only: a variant keyed on the operation having been watched. |

## Known Foreign Operations section

| Check | Expect | If it fails |
|---|---|---|
| **Rows.** While watching. | The section shows (open), one row per watched operation: the attacker's flag and name, the type's icon and name, months watched ticking monthly. Disappears with the last record. The Military panel's Covert tab shows the same. | |
| **Hover.** Row and type name. | Months, our network strength (matches the Agent Networks row), the monthly gain; the name's hover gives what the operation does to us. | |
| **Expose button.** A fresh row. | Enabled; a click fires `.4` then `.1` on the attacker (self-check OK line); the row reads "Exposure ordered" and leaves the list when the operation burns. | Greyed on a valid row: the `AddScope( 'iw_known', ScriptContainer.MakeScope )` link failed. Fallback: Expose opens an event listing the watched operations as options. |
| **Greyed states.** While `.1` is open on that attacker, and after one click. | Greyed, with the right tick/cross reasons. | |
| **Layout.** A long attacker name. | Wraps; doesn't push the flag. Row width matches the Networks rows. | |
| **Existing tooltips (pre-existing concern).** Stand down and priority steppers' hover. | Reason lines render. | They root at `JournalEntry` inside a datamodel item (gui gotcha #24); switch to `GetPlayer` as the Expose button does. |

## Domestic backlash

| Check | Expect | If it fails |
|---|---|---|
| **New game starts** with `common/political_lobby_appeasement/te_covert_appeasement.txt` present. | Normal start. | Remove the file and use `appeasement_special_events_negative`. |
| **Appeasement.** Catch an operation against a friend whose country has a pro-target lobby at home (and a subject spying on its overlord, `lobby_pro_overlord`). | The lobby's appeasement drops by −3/−5/−8 (Acknowledge) or −2/−3/−4 (Deny) by tier; its tooltip names the reason. No `Appeasement change failed` in error.log. | As above. |
| **`.1` tooltips.** Against a friend. | Infamy, relations (×1.5), then the home lines (appeasement, the scandal modifier). With no pro lobby, the "no lobby" line and the modifier. Against a non-friend, or a war-tier operation caught at war: no home lines at all. | |
| **Defender side.** A foreign operation exposed in a country with a pro-attacker lobby. | The lobby's interest groups carry "Foreign Ties Discredited" (−5/−10/−15% political strength by tier, ×1.5 if the attacker was a friend), fading. `.2` adds the public-anger paragraph. | Paragraph missing: move the two `triggered_desc` blocks from `.2`'s `desc` into its `flavor` chain. |
| **Named lobby in `.1`'s tooltips (2026-10-30).** Caught spying on a friend with a pro-target lobby at home. | The appeasement line names the lobby ("Appeasement of Pro-X Lobby changes by −5"). | No name or an error: `scope:iw_home_lobby` didn't survive from `immediate` to the click; pin the lobby in each option instead (`random_political_lobby` then `scope:` in the option body, keeping `test_covert_exposure_tiers`' guard counts). |
| **Named paragraphs in `.1` (2026-10-30).** As above, with a lobby in the target that favors us; then a non-friend; then a war-tier operation caught at war. | Friend: a home paragraph naming the lobby and its members, then one naming our friends' lobby in the target and its members. Non-friend: only the second. At war: neither. No raw `$covert_warfare.1.d$` text. | Raw `$key$` text: write the variants out in full instead of splicing. |
| **Members list (2026-10-30).** Any of the named texts (`.1`, `.2`, `.3`'s Expose). | `[…GetMembersDesc]` renders the lobby's interest groups ("Industrialists and Landowners"), reading naturally after "the". | Blank or an error in error.log (`GetMembersDesc` is proven only in vanilla's lobby notifications): drop the member clause and keep `GetName`, or pin the lobby's largest member (`ordered_lobby_member`, by clout) and name it with `gsInterestGroup`. |
| **Named lobby in `.2` and `.3` (2026-10-30).** A foreign operation caught at home, with a pro-attacker lobby. | `.3`'s Expose tooltip names the lobby and its members on a line of their own; `.2`'s public paragraph names them too. | |
| **Launch preview.** Hover a hostile operation against a friend, and against a non-friend. | The friend warning appears only for the friend. | If it shows for everyone, use a `custom_tooltip` whose text is a custom-loc keyed on the trigger. |
| **AI.** Observer run. | AIs don't launch the six formerly blocked operations against friends; they still spy on friends with espionage and pay when caught. | |

## Counterintelligence Support

| Check | Expect | If it fails |
|---|---|---|
| **Launch.** Hover the action on a friend, on a non-friend, and on an ally that already has a protector. | On a friend: the target's three +8 defence lines, the phase line and the "open arrangement" line, no detection warning. On a non-friend the friend line fails; with another protector the one-protector line fails. | |
| **Notification.** | The ally gets "[us] has begun supporting our counterintelligence services." | |
| **Launch toast on a hostile operation.** An AI launches an operation against a player. | Unknown, a question from before this branch: every covert action defines an `_action_notification_desc` addressed to its target. If the target gets a toast naming the initiator, targets learn of every launch by name, which undercuts detection as a whole, and the guide's detection section needs a sentence. The Notification row above is the same mechanism. | Nothing to fix in this branch. The fix is modelling operations without pacts (spec § D, option 3). |
| **Row.** The Operations section. | The ally's flag, its own icon (a black glove holding up a steel shield), "Counterintelligence Support in X", phase, priority stepper, "Detection Risk: none" with its hover, Stand down. Stand down clears the protector mark, so another country can launch it there. | |
| **Effect.** From month 6. | The ally's covert defences rise by +8 per axis, ×2 from month 12, ×1.65 / ×2 at priority 2 / 3 (its modifier breakdown). | |
| **Nothing for the protector.** | No Agent Networks row for the ally; Tradecraft doesn't rise from it; with only Counterintelligence Support running, Tradecraft decays. | |
| **Logs.** | No `failed for unknown arguments`, no unknown trigger for `covert_op_is_hostile` or `has_diplomatic_pact … is_initiator = yes`. No `VFSOpen` line for the lens icon `covert_counterintel_support_action.dds`. | |
| **Protector mark survives.** One month after launch. | The ally still carries `iw_cis_protector`; a third country's launch there is still refused. | If the mark vanishes while the operation runs, `is_initiator = yes` reads the other way: walk the pacts from the protector instead (`any_scope_diplomatic_pact = { is_diplomatic_action_type = covert_counterintel_support_action first_country = <protector> … }`). |
| **Stale mark.** Annex the protector, or remove the pact by console. | Within a month the mark is gone and a new protector can launch. | |
| **Mutual protection.** A protects B. | Note whether B can protect A or the no-duplicate line blocks it. | If blocked and unwanted, give the no-duplicate check `is_initiator = yes` for this type. |
| **AI.** Observer run, a bloc leader or overlord with a weaker friend. | It proposes at most one and keeps it at priority 1. A peaceful AI below major power with no rivals never funds a service, so never launches it (majors and great powers hold funding since #2406). | |

## Panels after the GUI audit (COV-1 to COV-14, 2026-10-27)

The Covert tab and the journal entry after the 2026-10-27 audit (`docs/audits/gui_audit/hegemony_covert.md`). No
self-check: nothing here rests on an engine fact script can test. Run any harness above that starts operations
(`te_debug_covert.1`, `.7`), or launch two or three operations by hand.

| Check | Expect | If it fails |
|---|---|---|
| **Names (COV-3).** Launch Incite Colonial Autonomy, Secure Loose Material or Survey Colony Defenses, then read the diplomatic action, the Operations row and, on the target's side, the Known row and the events. | One name everywhere: the action's without "Covert: ". The action names read "Covert: Survey Colony Defenses" (the action splices `iw_op_name_<type>`). | A raw `$iw_op_name_...$` in the Diplomacy panel: the engine does not resolve a splice in a diplomatic action's name; type the names into `covert_<type>_action` again, and keep `test_covert_op_registry` holding them equal. |
| **The row (COV-1, COV-4, COV-12).** The Operations section. | Each row leads with the target's flag (hover names it, click opens the country), then the operation's icon and its plain title. Hovering the title lists what it does at base strength as modifier lines, and "Strength now: ×2.00, for its phase and priority". A line "Exposure: Interference" (or Routine Espionage, Attack on a Government, Wartime Sabotage) carries the cost of a catch on hover; Counterintelligence Support has none. | Blank modifier lines: `GetStaticModifier(...).GetDesc` does not render in a datamodel tooltip; fall back to the action's description text. No Exposure line after a month: `iw_exposure_tier` is not written (`covert_op_refresh_exposure_tier`). |
| **Detection breakdown (COV-5).** Hover an operation's Detection Risk line. | A table: Base, their counterintelligence (with their capacity and defenses against ours), their network inside our service, our network there, Funding Stealth, Priority and the Efficiency factor, adding up to the figure on the row (within the 0.1% floor and the 50% ceiling). On a save from before the update, one line until the next monthly review. | |
| **Bars (COV-6).** The overview's Capacity and Tradecraft bars. | Thin lines at 20 / 40 / 60 / 80% on Capacity and at each Tradecraft tier's floor, each with its own hover ("Hardened from 60% of the world's best ...", "Seasoned from 60: Regime Change, ..."). No eye-shaped marker. The Tradecraft figure reads "42 · next 60", or "85 · top tier". | A line drawn at the bar's left end: the `marker` of a transparent progressbar does not follow its value here; compare the Colonial Empire bar's next-band line. |
| **Tradecraft hover (COV-7).** Hover the Tradecraft bar. | Its score and tier, this month's operations counted, the last change, and the next tier with what it unlocks. The gain and loss rules are in How Covert Warfare Works, not here. | |
| **Buttons (COV-9).** Hover Stand down and the priority − and + on a row; step an operation from 1 to 2 and from 2 to 3 below Established Tradecraft. | No ticked "can be identified" or "is one of ours" lines. The Tradecraft line appears only on the step to 3. A greyed button says why. | |
| **Funding section (COV-11).** At funding 0, funded with nothing running, and running. | The state line shows only while funded with nothing running; at 0 the overview and the Operations banner say so. | |
| **Network table (COV-12).** Two or three networks: one below strength 50, one between 50 and 75, one above (`event te_debug_covert.5` sets strength). | One table: a head (Country, Strength, Ops, Head Start, Report), then one line a network: a small flag (hover names the country, click opens it), the name, the strength figure with a bar and an arrow, our operations there, the head start ("1 month", "3 months"), and None, Partial or Full under Report. The columns line up under the head, and the rows are as wide as the Known Foreign Operations rows. Hovering the name gives what the network adds to catching their operations; Partial and Full give the report (their capacity and technologies beside ours, and from 75 how many operations they run against us); None and the Report head say from which strength each part comes. A long name ("Czechoslovakia", "United States of America") wraps in its column without pushing the others. | A blank flag or name: the `tiny_flag` datacontext or the name's chain does not resolve inside this datamodel; the Known rows read the same chain. A cell ending in "...": widen it and re-budget it in `test_covert_layout.NetworkTableTest` / `WidthBudgetTest`. |
| **Launch tooltip (COV-2).** Hover an operation's action on a country where we have a network, and on one where we have none. | "Our network there: 45, a head start of 2 months" (or "none yet, so no head start"), "Upkeep: +X/week at priority 1, at today's funding level", the detection warning, and one phase line naming Operation Phase, whose hover has the rest. | No network line on a country with a network: the `every_in_list` in `covert_op_launch_summary` does not render in an action's tooltip, or `THIS.Var` does not read the network container there. Fall back to a network-scoped script value read through `GetPlayer`, written onto the operator for the target when the panel opens. |
| **Type sizes (COV-14).** Read every section at the new sizes. | Rows and buttons at 17, titles and subheadings at 20, the overview at 16. Nothing ends in "...": "Established" in the overview's Tradecraft cell, "5 Covert Network" in the stepper, Stand down's label. | Widen the cell, then re-budget it in `test_covert_layout.WidthBudgetTest`. |

## Technology theft and stranded research (#1244, 2026-10-30)

Espionage's current-research theft now also checks the technology's prerequisites, by name. The log line the fix
removes is its test. The `covert_can_research_*` self-checks above say whether one `can_research` line could replace
those prerequisite lines. Load the Byzantium save before #1252's repair runs, or its two stranded countries are gone.

| Check | Expect | If it fails |
|---|---|---|
| **Stranded research.** Load the Byzantium game's 2013 autosaves, where LIB and UNA research Asteroid Mining without In-Situ Resource Utilization, and run a few months. | No `You need to acquire the technology before adding progress ... covert_tech_theft_generated.txt` line in `error.log`. LIB's military espionage on BYZ steals another military technology it could research now, or ends for want of one. | The line still names a `covert_tech_grant_era_N` grant: find the thief's operation in the save (`iw_stolen_last` is the technology's number in `covert_stolen_tech_name`) and compare its `acquired_technologies` with that technology's `unlocking_technologies`. |
| **Current research still stolen.** A country researching a technology its espionage target has. | The row's latest technology is that research, month after month, until it completes. | The prerequisite lines in `covert_tech_steal_<category>` don't hold for current research: check the generated branch against the technology's `unlocking_technologies`. |

## Priority fills operation slots (2026-10-31)

An operation now fills one operation slot per level of its priority (`covert_operation_slots_used`). No self-check: the
count is a script value over `iw_ops` the way the Grand Monuments values already sum their lists. Launch two or three
operations by hand, or with `te_debug_covert.1`.

| Check | Expect | If it fails |
|---|---|---|
| **Overview.** Raise one operation to 2, then 3. | "Operation Slots: n of m in use" and the lit case files rise by one a step, on the click; the hover reads "n in use by k operations, f free". Counterintelligence's unused-slot line falls by one a step. | Icons don't move until the next month: the GUI caches the script value; nothing in script waits for the pulse. |
| **Gate.** Fill every slot, then hover + on a row. | The button is greyed with a cross on "We have a free operation slot: each level of priority fills one more". − still works and frees a slot at once; a launch is refused for want of a free slot while they're all filled. | + stays clickable: `covert_possible_priority_up` isn't reading the live count. |
| **Lost slots.** Drop a slot (`remove_modifier` on a slot source, or lose rank) with an operation at 3. | It stays at 3 and keeps running; + is greyed until a slot is free; nothing is stood down. | |
| **AI.** Observer run, then switch to a great power at war with a rival. | Its overview never shows more slots in use than it holds, unless it lost slots while its operations stood higher. | |

## Standing order and follow-ups (2026-11-04)

The follow-up to an exposure is chosen in A Foreign Operation Uncovered, and the
Counterintelligence section's standing order can settle a catch with no event
(`covert_warfare.md` § Standing order and follow-ups). No self-check: every link
reuses one proven above (the roll's saved scopes reaching the target, the lock,
notices naming saved scopes). `te_debug_covert.7` option a catches every foreign
operation against us now.

| Check | Expect | If it fails |
|---|---|---|
| **Three exposures.** Catch an operation and hover each option. | "Expose them and shore up our counterintelligence" (default) previews Counterintelligence Alert; "…and expel their diplomats" previews −25 relations and the network losses; "…and turn it against them" the network of up to 25. "Let it run, and watch" is last. | |
| **No second event.** Pick each exposure in turn, on three catches. | The attacker's event resolves, then a feed notice names the attacker and the operation and says what followed: Operation Exposed (the alert shows among our modifiers), Operation Exposed, Diplomats Expelled (relations −25), Operation Exposed and Turned (a network inside them under Agent Networks). Foreign Interference Detected does not open. | A notice with raw keys or a blank name: the saved scope or `GetPlayer`'s record did not reach the notice. |
| **The expulsion's networks** (#448, #798). Run a network inside the attacker, note our network's strength under Agent Networks (and theirs inside us, from the attacker's side: switch to it before and after), then expel their diplomats, from this event or from Foreign Interference Detected (`covert_warfare.2` c). | Their network inside us falls by 25 (or is gone at the next monthly pass if that empties it), and ours inside them falls by 25 too. | No change: `covert_net_expel`'s `random_in_list` found no network for the target (`var:iw_target ?= $TARGET$`). |
| **The alert refreshes.** Expose two operations with shore up, a month apart. | One Counterintelligence Alert, renewed, not two. | |
| **Locked.** Catch two operations of one attacker in a month (or expose one while its first exposure is open). | The second waits under Known Foreign Operations as ordered and goes out once the first settles, with the follow-up chosen for it. | |
| **Panel Expose.** Watch an operation, then Expose it from Known Foreign Operations. | Operation Exposed, with the alert. | |
| **Standing order.** Click the Counterintelligence section's button through its five settings. | Ask → Expose most → Expose → Watch → Watch most → Ask, each name whole in the button; the tooltip names the current one and says what each does. | |
| **Watch.** Set Watch and catch an operation. | No event: a feed notice, Foreign Operation Watched, names the attacker and operation, and the row appears under Known Foreign Operations. | |
| **Expose / Expose most.** Set each and catch a mild operation, then (under Expose most) a severe one (regime change, nuclear sabotage). | The mild one is exposed with no event, then Operation Exposed; the severe one opens A Foreign Operation Uncovered. | |
| **Watch most** (2026-12-01). Set it and catch a mild operation, then a severe one. | The mild one is watched with no event, as under Watch (Foreign Operation Watched, a row under Known Foreign Operations); the severe one opens A Foreign Operation Uncovered. | The severe one watched too: the roll's `covert_code_tier_severe` test didn't see the operation's `iw_type_code`. |
| **Mute.** Message Settings lists Counterintelligence. | Muting it hides all four notices. | |
| **AI defender.** An AI that exposes a watched operation. | Its exposure still opens Foreign Interference Detected (its own choice); nothing changes for AI countries. | |

## Harness run, 2026-11-11 (1.15.1)

Run through `python3 -m game_qa` on a fresh 1836 game; figures and run folders in `docs/testing/game-qa-results-2026-11-11.md`.

`covert_can_research_current` OK (`held=75 can_research=75`).

## The world's best capacity, once a month (#1724)

The first holder to pulse each month stores `global_max_ic`, and a 25-day global lock (`iw_max_ic_lock`) spares the rest.

| Check | Expect | If it fails |
|---|---|---|
| **The figure is there.** Any game past the first month with the entry active: hover the overview's Capacity bar. | "of the world's best (N)" with N the leading service's capacity, well above 1, and the standing icon (Vulnerable … Fortress) as before. | N reads 1 and every holder's bar is full: `global_max_ic` isn't being set (the display starts at 1); read `has_global_variable = iw_max_ic_lock`. A lock that never lapses would freeze the figure. |
| **It refreshes.** The same game two months later. | N changes as the leading service grows or shrinks. | The same N month after month while capacities change: the lock isn't expiring. |

## Black Budget and Deep State hold idle Tradecraft (owner's play-test note, 2026-12-04)

At funding 4 (Black Budget) or 5 (Deep State), an agency with no operation running against another country keeps its
Tradecraft: the monthly pass skips the 0.25 drift (`covert_tradecraft_held_by_funding`) and records reason 2. Offline:
`test_covert_tradecraft.py`. Harness: `event te_debug_covert.3` sets Tradecraft (45 or 85) and runs a monthly pass.

1. **Held.** With no hostile operation running, step funding to 4, then 5: after a month the score is unchanged, the
   overview's Tradecraft arrow reads level, and its hover's last line reads "No change: no operation runs against
   another country. Our funding is high enough to keep our officers' skills fresh."
2. **Not held below.** Step funding to 3 with nothing running: a month later the score is 0.25 lower and the hover says
   the skills are going stale.
3. **The table.** In Funding Levels, the rows for levels 4 and 5 show the hold in their tooltip; rows 2 and 3 show none.
4. **How It Works.** The Tradecraft and Funding pages give the hold level as 4.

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
| **The operator's row.** With an operation against a country that runs its own covert service, hover the row's Detection Risk. | Two new lines: "Their Covert Funding: +N" (0.0 at the target's level 0 or 1; otherwise the matched part plus half the target's lead, one decimal: see the next section), and under "Efficiency Factor: ×F" the line "our X% against their Y%", with F = 1 - (X - Y) / 100 held to 0.2-1.5. X, Y and F all come from the last refresh: a change in our efficiency mid-month shows at the next pulse or click. The lines add up to the headline: (base - stealth + their funding - our network + their counterintelligence + their network + priority) × F, within 0.1 % and 50 %. | Their funding reads 0 for a funded target: `scope:iw_det_tgt.var:iw_funding_level` didn't copy (the limit is on the target). F stays at our level alone: `PREV.modifier:` in the operator's scope read the operator, not the target. |
| **Equal funding.** Operator and target both at funding 3, with about the same efficiency; then both at 5. | About 10 % at both, plus the counterintelligence and network lines (10 - 8 + 8 and 10 - 19 + 19; at the flat half of #2405 it was 6 % and 0.5 %). | About 6 % and 0.5 %: the counter is the flat half again. |
| **The owner's case.** The 2029 save (`/mnt/d/vic3te-data/crash-2026-12-04-1533/autosave.v3`), played as Byzantium with funding left at 5. Play one month, save, and read Russia's operations from the save: `scripts/analysis/save_country_probe.py --containers --owner RUS --var 'iw_detect\|iw_det_' <save>`. Not as Russia: Byzantium then becomes AI, and its funding rule overwrites level 5 (to 0 with no rival and no war, about 0.1 %; to 3 with a rival at peace, about 1.5 %). | Russia's Incite Colonial Autonomy against Byzantium has `iw_detect` about 11.7 (it read 0.1; 7.7 at the flat half; 17.2 at a share of 1) and `iw_det_tgt_fund` 13.5 (8 matched, half of Byzantium's lead of 11); its industrial espionage about 13.6 %. | `iw_det_tgt_fund` 0: Byzantium's level didn't copy (as in the operator's row above). |
| **The defender's view.** Our Counterintelligence section; step funding 0 to 5. | "Risk added to foreign operations" reads up to +0, +0, +3, +8, +13, +19 (the whole table, what an operator at our level or higher meets); its hover lists levels 2-5 in whole points. The funding stepper's hover has the line "Risk added to foreign operations against us: up to +now → +next points". | |
| **The shared row.** The Operations section's detection factors. | The efficiency row is labeled Covert Operation Efficiency and shows our efficiency as a plain percent (no minus sign); its hover gives the modifier's breakdown and says each operation's Efficiency Factor compares it with its target's. | |
| **A save from before the change.** Load one with operations running and hover a row before the first monthly pulse. | The pending line ("The full breakdown follows at our service's next monthly review"), then the full table after the pulse. | |
| **AI churn.** An observer run to the 2020s, or a late save played on a few years. | AI operations against funded rivals are caught more often (in the 2029 save the median running operation went from 5.5 % to about 13 % a month; equal great powers at 3 near 12 to 14 % since matched funding cancels, 8 to 10 % at the flat half). With the AI's weight (below), the reviewer's model, as upper bounds, gives China (at 1 against Russia at 3) about 29 exposures a decade and infamy about 38, under the decay of 50 (48 and 65 without the weight; 17 and 36 before #2397), and Russia (at 3 against Byzantium at 5) about 13 (20 without, 1 before; since matched funding cancels about 14, 26 without). | Exposures well above these: the relaunch waits longer than the model's three months only by the weight; see the AI's weight row. |
| **The AI's weight.** A late save or an observer run with a player, or an AI, at funding 5 and AI rivals at 3 or less. Count the AI's launches against that country, or the months from an exposure to the next launch against it. | Launches against a service two or more levels better funded about a fifth as often as against others: the odd attempt, not one a month. About a fifth of AI countries hold `iw_ai_dares_outspent` in any save (`save_country_probe.py --var iw_ai_dares_outspent`); **seen 2026-12-04**, a month into the copy of the November 2029 save: 10 to 19 AI countries held it, of the 60 to 119 with a covert funding level (bracketed by `any_country … count >= N` reads). The launches themselves were not counted. A player at 5 with three AI great-power rivals at 3 sees about 1 to 3 catches a year (3 to 5 without the weight); with three AIs at 1, about 1 to 5 (4 to 10 without). An operation already running when its target outspends it is left to run. | No AI holds the variable: the roll's `random = { chance = covert_ai_outspent_roll_pct }` read 0. Every AI holds it: it read 100, and the weight is off. |
| **AI Tradecraft and infamy over a decade.** An observer run through the 2020s; read AI Tradecraft (`iw_tradecraft`) and infamy every few years. | Between equal great powers at 3 an operation is caught near 12 to 14 % a month since matched funding cancels (8 to 10 % at the flat half), where one moderate operation averages about 22 to 40 Tradecraft (60 to 70 at the flat half); against targets at funding 0 or 1 near 13 %, about 27 (a mild one about 73). Great powers' infamy from exposures stays below the decay. | Tradecraft collapsing to 0 for most AIs: the lever is the moderate burn loss (6, `covert_tradecraft_burn_loss`), not the detection shares. |

## Matched funding cancels (2026-12-05)

The target's term is now `min(S(target), S(operator)) + 0.5 × max(0, S(target) - S(operator))`, S being the stealth
table (0 / 0 / 3 / 8 / 13 / 19 at levels 0-5): the part of the target's funding the operator matches cancels the
operator's Funding Stealth in full, and only the target's lead counts, at `covert_ops_defender_funding_share` (0.5).
The owner accepted the form on 2026-12-05: "this looks great!". Offline: `test_covert_detection_counter.py` pins both
parts over every pair of levels and the share on the lead only. What only the game can show:

| Check | Expect | If it fails |
|---|---|---|
| **The new term on the row.** As an operator at funding 3, an operation against a target at 5; then one against a target at 3; then, at funding 5, one against a target at 3. Hover each row's Detection Risk after the next pulse or a funding click. | "Their Covert Funding" reads +13.5 (8 matched, half of the lead of 11), then +8.0 (the same as our Funding Stealth line, so the two cancel), then +8.0 against our -19. | +9.5 / +4.0 / +4.0: the counter is the flat half. +19.0 in the first: the share read 1. |
| **The row's hover in words.** The same hover. | Under "Their Covert Funding" the line "Matched funding cancels out. Their lead counts at half." The hover stays clear of the screen's edge. | |
| **The defender's row and its hover.** Our Counterintelligence section at funding 5; hover "Risk added to foreign operations". | The row reads "up to +19" and fits its cell. The hover says the part of our funding the operator matches cancels out against the operator's Funding Stealth, that our lead counts at half, and lists levels 2-5 as +3, +8, +13 and +19 against an operator at our level or higher. | The row's value clipped: shorten it. |
| **The steppers and the concept.** Hover the funding plus and minus; open the Funding Stealth concept. | "Risk added to foreign operations against us: up to +now → +next points", whole points. The concept says "Funding matched by the target cancels out" and that the target's lead counts at half, with "up to +19 at level 5". | Figures with a decimal (+19.0): a format still reads one. |
| **Both at 5.** Operator and target both at funding 5, about the same efficiency and capacity, no networks; then with the operator's network full. | About 10 % a month, then about 5 % (at the flat half, 0.5 % and 0.1 %). | |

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
| **The steppers' hovers.** During that hold, hover the minus; then the plus. | The minus shows "We keep paying the upkeep of level 5 for N more days. A raise in funding is paid for at least 30 days." and its New weekly cost is level 5's. The plus states the rule in one sentence. With no hold running, the minus shows no such line. | The line shows with no hold: the custom loc's trigger (`covert_funding_held_level > covert_funding_next_level_down`) misreads. |
| **A plain cut.** Hold level 5 for over a month, then step down to 3. | The expense falls to level 3's within a few days (the scaling modifier's lag); no hold line. | |
| **The timer.** A save 31 days after a raise. | `iw_funding_raised_5` is gone (the engine's `days =` ran out). **Seen 2026-12-04** for `iw_funding_raised_4`, 35 days after its raise. | Still there: harmless, as the rule reads the date; note it. |
| **An AI's raise.** A save in which an AI great power went to war (3 to 5). | It holds `iw_funding_raised_5` dated the 1st of that month. An AI under the early unlock's cap (Professional) never holds a stamp above 2. | |
| **The Ministry's investment.** Raise and lower the Ministry of Intelligence and Security's investment level. | Note whether its efficiency (0.05 a level) changes at once. If it does, it can be toggled around the monthly roll the same way: record it for a follow-up; nothing is built for it. | |

## The AI's funding floor (#2406)

Not gates. Design: `docs/systems/mod_systems/covert_warfare.md` § AI Funding Management, **The AI's counterintelligence floor**. Two checks only, both of things a player never sees (another country's funding level) and no log reports.

| Check | Expect | If it fails |
|---|---|---|
| **Levels at peace.** A late save played on two months; read `iw_funding_level` of the countries that hold the Covert Warfare entry (`scripts/analysis/save_country_probe.py --var iw_funding_level`). | Every solvent AI great power at 3 or more and every major power at 2 or more, rival or not; one with `iw_last_exposed_age` under 60 a level higher. Lesser countries at 0 or 1 unless they hold a peopled colony or run a nuclear programme (2). | A great power or major at 0 that is not in default or near bankruptcy: the floor's limit in `je_covert_warfare`'s pulse. |
| **A decade of it.** An observer run through the 2020s; every few years read AI budgets, running operations and Tradecraft (`iw_tradecraft`). | No AI is pushed into borrowing by the upkeep (about 0.8 % of GDP a year for a great power at 3 with no operations, 0.5 % for a major at 2). More operators than before (unrivalled majors and great powers are funded, so can launch) and more exposures; Tradecraft does not collapse toward 0 across the AIs. | Deficits: lower `iw_ai_funding_floor_great_power` / `_major_power`. Tradecraft collapsing: `covert_tradecraft_burn_loss` (6), as in § Matched funding cancels. Too many operations: the operations' `evaluation_chance`. |
