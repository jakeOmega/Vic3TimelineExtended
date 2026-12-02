# Space fleets: positions on a quarter-month clock, and battles settled on contact

Status: design, 2026-11-25, from issue #2065 (the owner's calls of that day). The owner was away when it was written and asked that the issue's open questions be set at reasonable first guesses, to be retuned later; § 3 lists each guess. Part 1 is built in the first PR, part 2 in a second PR on top of it. Full Colonies only.

Builds on the fleets design (`docs/superpowers/archive/specs/2026-10-26-solar-colonization-fleets-design.md`: § 1.2 legs, § 6 orders, § 7 combat, § 14 the AI) and on `docs/systems/mod_systems/space_race.md` § Fleets, Space Command and combat.

## 1. Part 1: fleet positions on a quarter-month clock

### 1.1 Why

A leg takes whole months today, rounded half up with a minimum of one, and fleets land only on the 1st. In the late game every inner trip takes one month, so a nearby fleet gets there no sooner than a distant one, and the landing month is set by the month of the order rather than its day: a one-month leg ordered on the 25th lands six days later, one ordered on the 2nd takes 29 days. The AI orders on its own 30-day country pulse, which falls on a different day for each country.

### 1.2 The clock

- **Four ticks a month: the 1st, 8th, 15th and 22nd.** Not a true 7-day cadence, which would drift against the monthly launch windows. The gaps are 7, 7, 7 and 7 to 10 days; four make a month.
- **The tick index** is `te_history_month_index × 4 + q`, q = 0 on the 1st, 1 on the 8th, 2 on the 15th, 3 on the 22nd. The engine gives the month but no day of the month a script can rely on (`day_value` is undocumented and unused anywhere), so each tick stores its index in the global variable `sr_fl_tick`, and every reader goes through the script value `sr_fl_tick_now`: the larger of `sr_fl_tick` and `te_history_month_index × 4`. The second term makes a reading on the 1st right before the 1st's tick has run, and keeps the index moving if mid-month ticks stop.
- **The 1st** is the global monthly step (`sr_fl_global_month`, from `sr_sites_global_monthly`). It sets `sr_fl_tick` to the month's quarter 0, then queues the other three.
- **The 8th, 15th and 22nd** are three hidden events, `space_race_events.120`, `.121` and `.122`, queued with `days = 7`, `14` and `21` on one fleet power (the first alive in `sr_fleet_powers`), since the global pulse has no ROOT to queue on. The precedents are `te_pm_retooling_weekly_schedule` and `st_dp_escalation_weekly_schedule` (`common/on_actions/extra_on_actions.txt`). The events take no `trigger` (a delayed event's trigger is read when it is queued and again when due: `scripting_best_practices.md`, "A Delayed `trigger_event` Re-Checks Its Trigger"); `immediate` checks Full Colonies and calls `sr_fl_tick_step = { Q = 1 }` (2, 3).
- **A guard against running a tick twice.** `sr_fl_tick_step` runs only when `sr_fl_tick` is below the index it would set. A save loaded with the events queued, or a second fleet power queued by mistake, then does nothing twice.
- **The clock country dies mid-month.** Its queued events die with it. The 1st lands every fleet whose index has passed, since a landing tests `arrive <= sr_fl_tick_now`, and queues the next month's ticks on a live power.
- **What a tick does** (part 1): land every fleet whose index has come (`sr_fl_each_slot = { DO = arrive }`) and rebuild the location records (`sr_loc_rebuild`). The 1st does the same and then everything it does today. Part 2 adds the battles to every tick.

### 1.3 Legs in quarters

- `gen_launch_windows.py` emits every leg in quarters, `quarters_of(days) = max(1, floor(days ÷ 7.609 + ½))` (a quarter is `MONTH_DAYS ÷ 4`), keeping the minimum of one and the rule that a better drive is never slower. The scripts are renamed with the unit: `sr_leg_quarters_<drive>_<a>_<b>`, `sr_leg_quarters_rapid_<drive>_<a>_<b>`, and per slot `sr_fl_<n>_leg_quarters_<loc>` and the in-flight `sr_fl_<n>_leg_quarters`. The rename makes a missed reader an unknown script value at load, not a silent month read as quarters.
- **Earth's outbound legs** stop reading the colony fleets' transit (`sr_transit_<drive>_<body>`, which stays in months for colony fleets): they get their own quarters by `sr_launch_offset_<body>`, from the same departures and days.
- **Rapid response** keeps its rule on the new unit: one drive ahead; antimatter's own at three quarters of antimatter's quarters, rounded up, at least one.
- The issue's medians (2040–2080), for scale:

| Earth to | Antimatter: days · months now · quarters | Fusion torch: days · months now · quarters |
|---|---|---|
| Mercury and Venus | 18 · 1 · 2 | 32 · 1 · 4 |
| Mars | 22 · 1 · 3 | 39 · 1 · 5 |
| Asteroid Belt | 28 · 1 · 4 | 49 · 2 · 6 |
| Jupiter | 38 · 1 · 5 | 70 · 2 · 9 |
| Saturn | 51 · 2 · 7 | 107 · 4 · 14 |

### 1.4 Orders and landings

- `sr_fl_dispatch` sets `_depart` to `sr_fl_tick_now`, `_leg_quarters` to the leg and `_arrive` to their sum. An order given between ticks counts from the last tick, so it lands up to a quarter early against real days, never late.
- `sr_fl_arrive_at` lands a fleet once `_arrive <= sr_fl_tick_now`.
- **Readers in `gen_space_fleets.py` move to ticks:** the AI's reach test (`leg_quarters <= 24`, six months) and the inbound-first comparison; the attack test (`sr_fl_ai_attack_quarters = 48`, twelve months); `sr_loc_inbound_first_<loc>`; the card's weeks left (`sr_disp_fl_<n>_weeks_left`) and transit fraction; the destination popup's trip; the Locations strip's first landing; the Hostile Fleet cell and the Earth alert's landing (`sr_earth_alert_arrive`, `sr_fl_alert_arrive`); the console's landing (`sr_fl_debug_land_at`).
- **The panel counts the trip in weeks.** A tick is called a week in player text ("lands in 3 weeks"), since the ticks fall a week apart but for the month's last. The player guide's Hostile Fleet cell, fleet card and destination button follow.
- **Old saves.** Fleets shipped in release 1.3.4, so fleets in flight exist in players' saves. Once a save (`sr_fl_ticks_migrated`), on the first 1st after the update and before any landing, every slot in flight has `_depart` and `_arrive` multiplied by 4 and `_leg_months` turned into `_leg_quarters` the same way, and the two alert variables likewise. A fleet then lands on the 1st of the month it would have landed in.

### 1.5 What stays monthly

Space Command's build, upkeep, docking, refuel, repair, refit, supply and attrition; the marines' refill; personnel; modules; colony fleets, shipments and settlers; launch windows (by departure month: a leg's figures are read in the month it leaves); the AI's review and attack planning (its 30-day country pulse); and in part 1 the combat round itself.

### 1.6 Checks

- **`fleet_leg` self-check**, in ticks: OK at the first landing on time (`late < 1`), BROKEN at the first landing four ticks (a month) or more after its index.
- **`fleet_clock` self-check, new**: OK the first time a 22nd's tick runs; BROKEN on a 1st when the previous 1st queued the clock on a country still alive and the 22nd never ran (`sr_fl_tick` short of the previous month's quarter 3). The fallback, should it read BROKEN: tick from every fleet power's own `days = 7/14/21` events instead of one, the guard keeping it once.
- Tests: `test_launch_windows.py` (quarters, never slower, at least one, the exact legs' own tables, rapid response), `test_space_fleets.py` (the clock's wiring, the guard, dispatch and landing on ticks, the readers, the migration) and `test_space_fleet_window.py` (weeks).
- Play-test list (`docs/testing/solar-colonies-playtest.md`): a fleet ordered on the 3rd lands on the tick its weeks say; the card counts down by a week a tick.

## 2. Part 2: battles settled on contact

### 2.1 Why

Combat is a month-long Lanchester round at every location on the 1st (`sr_fleet_k` 0.1 a month), with who fights set by posture; battle and siege share one round (`sr_combat_at`'s step 3 adds the Defences' fire to the fleets' losses); nothing retreats; and the AI's defence sends its strongest free fleet without comparing it to the attacker. Battles that take months fit weapons with no cover poorly: missiles and impactors at kilometers per second, lasers at light speed.

### 2.2 A tick's order

On every tick, the 1st included: landings, the location records, then at each location where two powers at war meet: the AI sets its fleets' Engage / Avoid (§ 2.7); at Earth the ground-to-orbit batteries fire once (§ 2.5); the battle (§§ 2.3, 2.4); the broken fleets leave (§ 2.4); the records (§ 2.8). On the 1st the siege's monthly step follows (§ 2.6). An order changed mid-week takes effect at the next tick, so no button runs combat.

### 2.3 Who fights

A per-fleet setting, **Engage / Avoid** (`sr_fl_<n>_avoid`; absent is Engage, a new fleet's default), separate from posture, decides each pair of fleets at war at a location:

- Both engage: they fight.
- Neither engages: no battle.
- One engages: they fight if the engager's **pace** (`sr_fl_<n>_pace`: its drive, one ahead for rapid response alone) is at least the avoider's, or if the avoider is **tied** there. A fleet is tied when its owner holds a colony at the location (`sr_loc_held_<loc>`), when it closes in (posture 3), interdicts (4), or stands off (2) where there is a hostile world (`sr_fl_<n>_has_hostile_world`, the blockade's case). Earth counts as everyone's colony, so at Earth every fleet is tied and any engager catches any fleet.
- Fleets are compared one by one: a slow fleet can be caught while a faster one of the same nation gets away.
- Posture keeps what it does to colonies (blockade, siege, interdiction) and no longer decides who fights whom.

### 2.4 The battle

- **Settled in one call.** Every fleet in a fighting pair at the location joins. The round repeats in small steps inside a bounded `while` until no fighting pair is left. In each step, each fleet's fire is shared among the hostile fleets it is paired with in proportion to their strength, and each fleet loses `sr_bt_k` (0.05) × its strength × the sum, over the fleets it is paired with, of their fire per point they engage. That is the square law of today's round, per fleet instead of per posture, so allies and three-way wars work as they do now. Losses go on through `sr_fl_take_losses_at` (screens first, half destroyed, half damage). Strength and fire are read again each step. The step size sets how fine-grained the fight is, not how long it takes: an even fight breaks in about 14 steps. A ceiling of 60 steps (`sr_bt_max_steps`) stops a fight of fleets with almost no fire (tenders against tenders); it goes on at the next tick.
- **Each fleet breaks on its own.** A fleet breaks once it has lost `sr_bt_break_share` (0.5) of the strength it brought to this battle (measured after the batteries' fire at Earth), and drops out of it. After the battle it heads for the nearest dock it may depart for (Earth, or a location where its owner holds a Spaceport; nearest by its quarters), through the same `sr_fl_<n>_may_depart_<loc>` an order passes. A fleet already at a dock (Earth, or its own Spaceport) stays there. With no dock in reach it stays where it is, out of this battle, and can be caught again at the next tick. The break share is counted afresh in each battle.
- A fleet below `sr_fl_minimum_strength` drops out as destroyed; the monthly step clears it, as today.
- **The Orbital Battlestation** is in the loop at Earth, for its owner: it always engages, is always tied, never breaks, and fights until its strength is gone. It regains 10% a month as today.

### 2.5 The ground-to-orbit batteries

They stay outside the loop: once a tick, before the battle, each owner's batteries fire on the fleets at Earth of every power at war with it, shared by strength. A tick's losses are `sr_fleet_k × sr_battery_tick_share (0.25) × their fire`, so a month of ticks deals what a month's round deals today. The kinetic part's debris is a quarter of today's a tick, and only when there was a fleet to fire on.

### 2.6 The siege, monthly

The siege stays on the 1st: the Defences' fire on fleets closing in, integrity, seizure, destruction and blockade, with their monthly figures (`sr_fleet_k` 0.1 for the Defences' fire, integrity regained a month, `sr_destroy_months`). It is today's `sr_combat_at` with the fleet-against-fleet losses taken out: the gather by posture stays (closing-in strength and fire on Defences, marines, fire to destroy, the hostile stationed strength that shares a closing-in fleet's fire and bars a seizure, the Orbital Battlestation counting as stationed at Earth), the Defences' losses on closing-in fleets stay, and so do debris at Earth and the worlds' step. The batteries and the battle records leave it. A relief fleet fights the besieger when it lands, either way, through the battle.

### 2.7 The AI

- **Engage or Avoid, each tick at a location with hostile fleets:** it engages when its win test says it would win and avoids otherwise. The test is the square law's: our fleets' strength there × their fire against the same product for the fleets there of every power at war with us, the Orbital Battlestation counted on its owner's side at Earth. It engages when ours is at least theirs (`sr_fl_ai_engage_margin`, 1).
- **`sr_fl_ai_defend` gets the test.** For a threatened location: hostile = the fleets there and on their way; ours = ours there and on our way. Already winning: nothing is sent. Else the strongest free fleet that reaches in time, if it makes ours win; else every free fleet that reaches, if together they win; else none. So the AI holds back or combines fleets instead of feeding them in one at a time. The old gate (send nothing while any fleet of ours is there or bound) gives way to "already winning".
- The attack rule's 1.5× margin stays.

### 2.8 Records against the new cadence

- **`.101`**, the battle report: one per battle, at most one a tick for a country (`sr_battle_notice_pending` for 6 days, where it was 25). A tick of the batteries' fire alone, with no battle, still makes a report and a war support verdict, as a month's round did, but at most once a month (`sr_battery_notice_pending`, 25 days), so a fleet sitting under a blockade isn't reported weekly.
- **`sr_loc_battle_<loc>`** stays a month stamp: the Locations strip reads it as "a battle this month or last".
- **`sr_site_bombard_<key>`** against `sr_destroy_months`: unchanged, as the siege stays monthly.
- **War support's `sr_ws_battle`**: set by each battle for 30 days, as each month's round set it; the later battle's verdict stands.
- **Debris at Earth**: every point lost in a battle there, at today's figures.

### 2.9 The panel and the guide

- An **Engage / Avoid** button among a fleet's orders, on the card (in flight beside the landing, and on the posture line's target row where that shows: the card's orders line is full) and on the Fleets window's page (always, under the Orders heading), its hover giving the rule of § 2.3. It takes effect at the next tick. Like a posture, it can be changed only with a Space Command; without one a fleet keeps the setting it had.
- The player guide's Battles in space is rewritten: battles on contact, Engage / Avoid, pace and ties, the break and the retreat, the batteries once a week; the posture table keeps what each posture does to colonies.
- The system doc's combat section and the fleets design's § 7 point here.

### 2.10 Checks

- Self-check **`fleet_battle`**: OK at the first battle that ends with a break or a fleet destroyed inside the step ceiling; BROKEN at the first that reaches the ceiling with units still paired whose fire is at least half their strength (fleets with real fire the steps didn't settle: the step size or the ceiling is wrong), with the figures. Tenders on tenders reach the ceiling rightly and don't count.
- Tests: the battle's wiring (every tick, after the landings and the batteries; the siege only on the 1st), the pair rule, the break, the retreat's gate, the batteries' share, the AI's two tests, the records. `test_space_fleet_battle.py` runs the loop itself from the script files in fixed point (test_space_fleets' `_Fx` with countries): an even fight breaks both in 12 to 16 steps, a 2:1 costs the winner 11.4% (the continuous square law's 9.9%), and tenders reach the ceiling.
- Play-test list: `event te_debug_space_race.6` option o (the strongest enemy puts a fleet at Earth) and n (fill the reserve), then watch a battle settle within the tick, a break and a retreat, an Avoid that escapes and one that is caught.

### 2.11 After review (PR #2069)

- **A battle needs a fleet to keep going.** Fleets can break; the Orbital Battlestation can't. A step with no fleet paired (two battlestations at war at Earth and no fleet between them) is taken only as a battle's first step, at `sr_fleet_k` × `sr_battery_tick_share` (a quarter of the old month's fire, as the batteries), so two battlestations no longer grind each other to nothing within the week, and the self-check's BROKEN counts only fleets left paired.
- **An Avoid fleet lands on Station** where its country holds no colony (`sr_fl_arrival_posture_at`), since a Stand off where there is a colony it may attack ties it and the battle of its landing tick would catch it. Its player stands it off to blockade, and is caught from then on.
- **The AI chooses Engage or Avoid only with a Space Command**, as a player's fleets keep their setting without one.
- **The AI's defence** settles which fleets may go before sending any, sends them strongest first until the win test passes (not all), and keeps its fleets at Earth home while an enemy fleet is at Earth or on its way (`sr_fl_ai_earth_threatened`).
- **One report a tick:** a batteries-only report queued at Earth is taken over by a battle elsewhere in the same tick (`sr_battle_notice_batteries`, a day), not followed by a second.
- Quality × readiness is read once a power a battle (`sr_bt_qr`), and the building searches start with `has_building`.
- Left as designed in #2069, and changed in § 5 at the owner's word: a broken fleet at a dock (Earth or a Spaceport) stays and is fought again the next week, losing half of what it then brings each time; allies don't pool in the AI's two tests.

## 3. The open questions: first guesses

| Question | First guess | Why |
|---|---|---|
| The break share | 0.5 of the strength a fleet brought to the battle | The issue's "about half"; a 2:1 fight then costs the winner about a tenth |
| The siege on the monthly step or the tick | Monthly | All its figures are monthly (integrity regained, three months to destroy, the Defences' 0.1); moving it would retune them all for little |
| The batteries' fire per tick | A quarter of a month's | A month of ticks deals what a month's round deals today, so their tuning holds |
| A forecast in the destination popup and the alerts | Not in these PRs | The popup already shows the enemy's strength there and on its way; the AI's win test is the figure to show if wanted (a follow-up issue) |
| The step size and ceiling | 0.05 a step, 60 steps | An even fight breaks in about 14 steps, a 4:1 in 3; the ceiling only bites on fleets with almost no fire |
| The AI's engage margin | 1 (win or draw) | "Engages when its win test says it would win" |

## 4. Follow-ups, separate

- Stances in place of Engage / Avoid: Avoid, Hit and run (breaks early), Regular, Fight to the last (never breaks) (issue #2065). Done in § 5.1.
- A battle forecast in the destination popup and the alerts (§ 3). Done in § 5.4.
- #2057 (supply in flight) touches the same transit code; #2053 (the Fleets tab's frame rate) matters now that the card gains a control.

## 5. The third PR: stances, the retreat, friends, the forecast

The owner, 2026-11-25, after #2068 and #2069 merged: "A broken fleet at a dock stays there and is fought again the next week. This doesn't seem right, unless you have no other docks. Can we swap?"; the AI's not counting allies "would be nice to change, if it is straightforward"; and the forecast and the stances, "hit and run, fight to the last". The figures below are first guesses, as § 3's.

### 5.1 Stances

`sr_fl_<n>_stance` takes the place of `sr_fl_<n>_avoid`: 1 Avoid, 2 Hit and Run, none Engage (a new fleet's), 4 Fight to the Last; `sr_fl_<n>_stance_value` reads 3 for none. A stance sets two things in the battle (`sr_bt_set_stance`): whether the fleet engages (all but Avoid, so § 2.3's pair rule is unchanged) and the share of what it brought that it keeps before it breaks (`sr_fl_<n>_bt_keep`):

| Stance | Engages | Breaks after losing |
|---|---|---|
| Avoid | No | A quarter (`sr_bt_break_share_early`, 0.25): caught, it wants out |
| Hit and Run | Yes | A quarter |
| Engage | Yes | Half (`sr_bt_break_share`, 0.5) |
| Fight to the Last | Yes | Never: it fights until destroyed, the enemy breaks, or the step ceiling, and goes on the next week |

- Avoid still lands on Station where its country holds no colony (§ 2.11).
- The BROKEN self-check leaves out fleets that can't break (`bt_keep` 0), as it does the battlestation: two fleets fighting to the last take about 150 steps from even to the minimum strength, past the ceiling of 60, rightly.
- **The panel.** The card keeps one button (168 wide, its word alone, for Fight to the Last; in flight the transit track shrinks to 96 beside it): its word the stance in force, a click the next, Fight to the Last back to Avoid (`sr_fleet_stance_sgui`); its hover names both and gives the next one's rule. The Fleets window's page has four buttons, two to a line beside the caption, the one in force lit (`sr_fleet_set_stance_sgui`, scope:pick), as the posture buttons. Only with a Space Command, as before.
- **The AI** sets Engage or Avoid as before (§ 2.7), now by its side's test (§ 5.3); it leaves Hit and Run and Fight to the Last to players. An AI that avoids and is caught breaks at a quarter.

### 5.2 The retreat

A broken fleet leaves for the nearest dock it may depart for, wherever it is: `sr_fl_<n>_may_depart_<loc>` is never its own location, so a fleet broken at a dock goes to another, and one with none in reach stays (and can be caught the next week). A fleet broken at Earth with a Spaceport in reach leaves Earth.

### 5.3 Friends in the AI's tests

A friend of a power at a location is another fleet power at peace with it and at war with one of the powers bringing fleets there against it (`sr_fl_friend_of`, reading the `sr_fc_foe` marks the loop of theirs sets, `sr_fc_mark_foe`, and clears after). An ally in another war, whose enemy has nothing there, is none, and a power interdicting us there, on theirs, is never on ours too (review of #2073). In the battle (`sr_bt_ai_choose`) the AI's side is it and its friends there, against every power there at war with it, each by strength × fire, whatever the friends' stances (a player's Avoid can still be caught). In the defence (`sr_fl_ai_defend_<loc>`) ours is ours and our friends' there and on their way. Two AIs on one side each run the same pooled test, so they agree.

### 5.4 The forecast

- **The sums** (`sr_fc_sums_<loc>`, generated, into the defence's locals): theirs, every power at war with us there and on its way; ours, ours and our friends'; at Earth each side's Orbital Battlestations (`sr_fc_bs_add`). Fire is `fire_fleets` × quality × readiness, as the battle's.
- **The verdict** (`sr_fc_judge`): the ratio R = (ours' strength ÷ theirs) × (ours' fire ÷ theirs). Clear win at R ≥ 3 (`sr_fc_clear`; a 1.75 : 1 force of like ships), costly win at 1 ≤ R < 3, defeat at ⅓ < R < 1, rout at R ≤ ⅓ or with nothing of ours. The winner's loss, while the loser loses half (both engaging): 1 − √(1 − 0.75 / R) when we win, 1 − √(1 − 0.75 R) theirs when they do (`sr_fc_break_loss`, 1 − (1 − `sr_bt_break_share`)²; `te_set_sqrt`). At 2 : 1 strength (R = 4) it is 9.9%, § 3's tenth.
- **The destination popup** gains a Battle column (96 wide; the rows 756, the popup 884): the verdict word on the tier ladder's colours (rout red, defeat gold, costly win yellow, clear win green), blank with no enemy there or on its way, its hover the sums with this fleet added and the loss. It is worked out on the destination button's click (`sr_fleet_pick_sgui`'s effect, `sr_fl_fc_slot_at`), since a square root is an effect's and a live script value per row and frame would cost the panel; a popup left open over a week shows the figures of when it opened, and its hover says so.
- **The alerts**, `.100` (a hostile fleet bound for our colony) and `.111` (Earth threatened), add a sentence with the verdict, or that we have nothing there or on the way that can fight (tier 5), worked out in their immediate (`sr_fc_note_alert`) and cleared after, each in a variable of its own (`sr_fc_alert_tier_loc`, `_earth`) so the two open at once keep theirs (review of #2073). Their text gives the verdict only: a key named in `AddLocalizationIf` can't read the event's scope.
- The forecast leaves out the batteries at Earth and each fleet's stance; the hover says so. Its square root is `te_sqrt`'s table (within 0.5%), and the tests run that table.
- Left for the owner (review of #2073): a fleet broken at Earth now leaves Earth for a Spaceport in reach, handing the enemy Earth's orbit (and its blockade) where it used to stay and fight again; an AI that avoids breaks at a quarter even where it is tied defending its own colony; the defence leans on friends' fleets the AI doesn't command, which their own AI may send elsewhere.

### 5.5 Checks

Tests in `test_space_fleet_battle.py`: each stance's break (Hit and Run and a caught Avoid at about 73 of 100, Fight to the Last never, destroyed rather than break when it loses, two that never break reaching the ceiling with no BROKEN), the card's step and the page's set; the retreat from a Spaceport home, and staying with nowhere else; friends engaging together, the enemy seeing them together, a power at peace with all no friend, the defence counting a friend there; the forecast's tiers and losses, the popup counting this fleet and friends, the alert with nothing of ours. In game (the play-test list's step 12): the buttons' fit, the column, the alerts' sentence.

## 6. Pursuit (issue #2075)

The owner, 2026-11-25: "a fleet with better drives should be able to pursue and attack an enemy until completely destroyed, even if it tries to flee, but it shouldn't be forced to do so." The rules below are the owner's answers of 2026-12-02, as the coordinator relayed them, and the decisions made in building it.

### 6.1 The order

- **Pursue** is an order of its own beside the stance (`sr_fl_<n>_pursue`, set or absent), off for a new fleet and for every fleet in a save from before it. It is set on the Fleets window's page, under the four stances (`te_sr_pursue_toggle`, 180 wide as a stance button: "Pursue: On" or "Pursue: Off", a click the other, `sr_fleet_pursue_sgui`), not on the card, whose orders line is full. Only with a Space Command, as the stance.
- **Avoid.** Any stance but Avoid may pursue. The toggle stays clickable under Avoid and does nothing while the fleet avoids (`sr_bt_set_stance` sets `bt_pur` only for a fleet that engages); its hover says so. Decision: the order is kept apart from the stance, so a player can set it before leaving Avoid and keep it across a change of stance, and a greyed toggle under Avoid would read as an order lost.
- **The slot's life.** Pursue is one of `SLOT_VARS`, so `sr_fl_clear_at` clears it with the stance: a new fleet and the new fleet of a transfer start with it off; a fleet merged into another (`sr_fl_transfer_into`) leaves the receiving fleet's order as it was, as its stance; a revolution's winner inherits it, a country variable; switching the rule off leaves it inert, as the stance.

### 6.2 The battle

- **A broken fleet stays in the battle** (`sr_fl_bt_apply_at` no longer removes `bt_in` when it breaks), as a target: § 2.3's pair rule holds while neither of two fleets is broken; once one is, the two are paired only while the other **pursues** it: Pursue on, engaging, not broken itself, and **strictly faster** (`bt_pace`, the drive, +1 for a fleet of rapid response alone). Being tied no longer counts once a fleet is broken, at Earth too: there being tied decides only whether a fleet is caught when the battle starts (owner's rule 5). Two broken fleets never fight. A fleet no faster than the broken one can't follow it.
- **The steps go on** while any pair is left: until the broken fleet is destroyed (below `sr_fl_minimum_strength`), the pursuer breaks, no pursuer is left, or the ceiling (`sr_bt_max_steps`, 60). A broken fleet that no enemy pursues is paired with nothing, so a step that finds no pair ends the battle as before; only then does a broken fleet that survived leave (§ 5.2).
- **The pursued fleet's fire** is `sr_bt_pursued_fire`, 0.75 of its fire (`sr_fl_bt_snap_at`), and it fires only at its pursuers. The owner: "Three-quarters, pursuit is cheaper than a regular battle, but given the losses are nonlinear, I think we should still give most of the fire to the fleeing fleet".
- **Pairs are per fleet**: a pursuer goes on fighting the enemy fleets that haven't broken, its fire shared among its pairs by strength as before.
- **Fight to the Last** keeps nothing back (`bt_keep` 0), never breaks, and so is never pursued.
- **The Orbital Battlestation** never pursues (`sr_fl_bs_bt_pur` 0, pace 0).
- **Counting.** A fleet run down (broken, then destroyed in pursuit) counts once among the battle's ends, when it broke; its destruction adds to `sr_bt_run_down` instead, and its `bt_broke` is cleared so it doesn't try to leave. Its strength lost is in `sr_bt_lost` as any other, so war support's rout (a side's force there destroyed outright) follows from it.
- **Cost.** Pursuit costs the pursuer nothing beyond the fire it takes (rule 6, the coordinator's default, for the owner to change: a propellant or supply charge would be the obvious one).
- **Examples** (Mars, warships alone, A faster with Pursue on, B on Engage): 200 against 100, B breaks at 43 after 6 steps and A runs it down in 5 more, at 172 against the 177 it keeps without pursuing; 150 against 100, 16 steps against 8, A at 112 against 120; 120 against 100, 24 steps against 10, A at 69 against 82. At 101 against 100 both break in the same step, and neither pursues.

### 6.3 The AI

With a Space Command, `sr_bt_ai_choose` sets Pursue on where its side's strength × fire is at least `sr_fc_clear` (3) times the enemy's, the same products its engage test sums and the forecast's clear win, and off otherwise (`sr_fl_bt_ai_at`, before the stance is read into the battle). Whether a fleet is faster than a broken enemy is the pair rule's, fleet by fleet. Without a Space Command its fleets keep the order they had, as their stance.

### 6.4 The panel and the forecast

The forecast's arithmetic is unchanged: it reckons the loser's loss at its break. Its hover (`je_space_race_widget_fc_<loc>_tt`) gains a line, `sr_fc_pursuit_note`: "A broken fleet can be run down by a faster enemy." To keep the hover under the long-tooltip audit's 500 characters (Mercury & Venus's ran to 596 with a longer line), its "by the square law of strength and fire" went: the player guide explains the square law. The battle report (`.101`) is unchanged: a "destroyed in pursuit" line needs a figure kept per power, a note for it, an `if` in the event and a clear in its after block, more than one line; left for a follow-up.

### 6.5 Self-checks

- `fleet_battle`'s BROKEN keeps its rule: units still paired at the ceiling that could break, with fire at least half their strength. A pursued fleet counts at the fire it fires, three-quarters, so a pursuit the ceiling cuts short is BROKEN only where the fire is real.
- `fleet_pursuit`, OK only, once a game: the first battle in which a broken fleet was run down inside the ceiling (`sr_bt_pursuit_check`). There is no BROKEN of its own: the engine fact pursuit rests on (a broken fleet kept in the loop as a target) shows as this OK, and a pursuit with real fire that the ceiling cuts short is `fleet_battle`'s BROKEN.
- Found on the way: `sr_fl_bt_count_at` counted the pair mark of a fleet that had left the battle (`sr_bt_engaged` resets it only for a unit still in), so once every fleet had broken or been destroyed beside two Orbital Battlestations, they went on exchanging full steps to the ceiling rather than stop (§ 2.11's rule). It now asks the fleet be in.

### 6.6 Checks

Tests in `test_space_fleet_battle.py` (`PursuitTest`, `PursuitCeilingTest`): a faster pursuer runs a broken fleet down inside the ceiling (no retreat, counted once, war support's rout, the OK logged); Pursue off lets it go; an equal or slower pace can't follow; rapid response alone is a drive ahead; Avoid never pursues; Fight to the Last is never pursued; at Earth a slower engager doesn't pursue and a faster one does; one step by hand, the pursued fleet's fire at 0.75 and the pursuer's fire shared with an unbroken enemy; two broken fleets never fight; the AI on at R 4 and off at R 2.25, and keeping its order without a Space Command; the toggle and its gate; the forecast's hover line; a ceiling pursuit at reduced fire with no BROKEN and one with real fire BROKEN; the pair mark of a fleet gone. `test_space_fleet_window.py`: the page's toggle, its slot and its width. In game (the play-test list's items 23 and 24): the toggle's fit under the stances, and a pursuit seen.
