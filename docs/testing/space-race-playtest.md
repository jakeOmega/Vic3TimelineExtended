# Space Race play-test checklist

What the next play-test of the space race should look at. In-game checks don't gate the merge (CLAUDE.md, "In-game checks"). Launch windows and orbital debris have their own list in `docs/testing/global-commons-playtest.md`.

## Progress in months (2026-10-25)

Every event that moves a milestone's progress moves it by whole months of the programme's pace, recorded when the event fires (`docs/systems/mod_systems/space_race.md` → Space Race → *Progress in months*). Nothing here rests on an unverified engine fact (the pace is a `set_variable` of a script value, the amount an inline script value in `change_variable`), so there is no self-check; these are display and feel checks.

1. **A setback's tooltip.** Run a milestone at a pace you can read on the overview (the headline's "+N/mo"), then fire a setback (`event te_debug_space_race.1` option j, or wait for the roll). Each option reads "Lose N months of this milestone's progress (-X)", with X = N × the pace to one decimal, and not 0. A minor setback (Safe or Standard) offers 1 to 4 months, an Ambitious failure 4 to 6. On Ambitious the pace, and so X, is half again as large.
2. **The bar drops by what the tooltip said.** Pick an option and read the milestone's progress before and after: it falls by X, or to 0 when the milestone had less than X. On Solar System Colonization with fleets staged in orbit (more than one goal of progress), it falls by X and never by more than one goal.
3. **Funding while the event waits.** With a setback open, cut every milestone's funding to 0, let a day pass, and pick an option: the tooltip and the loss still use the pace from when the setback struck. The same for a windfall (event `.49` or `.50`) after raising funding.
4. **Windfalls.** An in-progress event (`.30`, `.40`, `.49`, `.55`, …) reads "+N months of mission progress (+X)" and every milestone it names gains X. The gambles (`.44.b`, `.46.b`, `.54.c`) show each outcome's months under its chance.
5. **The notice.** When another power completes a milestone, the notice's first option reads "+1 month of mission progress" and moves every milestone we have under way by our pace.
6. **The panel's text.** How the Space Race Works → Setbacks describes months, not percentages, and the Setback Risk concept says a setback loses some months of progress.

## The Space Race tab between milestones (2026-10-25)

The Timeline Extended window's Space Race tab stays open once the country is in the race, and opens with Space Powers and Orbit (`docs/systems/mod_systems/space_race.md` → Space Race → *The tab's own sections*). No self-check: everything here is display, and each item fails visibly (an empty row, a raw key, a blank name). Three accessors are new to the mod and are named with their fallback.

1. **The tab stays open.** Complete Suborbital Flight with Orbital Flight not yet possible (no Guided Missiles): the tab stays enabled, its Milestones note shows, and How the Space Race Works is still at the foot. Start Orbital Flight: the note goes and the milestone's block appears.
2. **Our row (`GetPlayer.GetCapital` as a datacontext: new).** The first Space Powers row names us, with our programme's eight icons matching the overview's Programme row and "<milestone>: N%" equal to that milestone's own progress. If the row is blank, store our capital in the monthly refresh (an `sr_power_self` slot) and read it like the others.
3. **The other powers.** Before the first monthly pulse after the tab opens (or on a save from before this change), the note "listed from the start of next month" shows; after it, the rows. Each row's name, icons and hovers are that power's, in the third person ("achieved, first in the world"); the estimate's band is the Rivals rows' for the same rival and milestone (open a milestone we both run and compare). Since audit SPC-9 every power is a row (see the next section).
4. **The debris row on the tab.** Its loc now roots on `GetPlayer` instead of `JournalEntry.GetCountry`: it reads the same in Mission Control and in Orbit, hover included.
5. **The last strike (`global_var:<country> = { save_temporary_scope_as }` printed through `SCOPE.sCountry`: new).** Strike someone (at war, with Guided Missiles and a Space Program), then hover Anti-Satellite Strikes So Far: "The last: <us> struck the satellites of <them>, 0 months ago". If the names are blank, print each country from inside its own `global_var:` scope (`[THIS.GetCountry.GetName]`, the Cultural Hegemony leaderboard's form) on two lines.
6. **Our satellites.** On the target's side (switch to it, or have an AI strike us): Disrupted, with the months left and the modifier's effects on hover; after the disruption, Intact with the cooldown's months; with no Space Program or orbital megaproject, None in Orbit.
7. **Our strike (`IsValid` read from loc, where the window's tab tooltips read it from `.gui`).** Not Ready before Guided Missiles or with no Space Program, the hover listing what is missing with ticks and crosses; Ready after, the hover listing every enemy with something in orbit, a struck one marked with its months.
8. **Cost.** Late game, with Space Powers and Orbit open, the frame rate holds (the rows read a code and the icons' values per frame; Our Satellites walks our buildings).

## The GUI audit wave (2026-10-27)

The space race panel's share of the GUI and localization audit (`docs/audits/gui_audit/space_seabed.md`, SPC-1 to SPC-19). Colonization's own items are in `docs/testing/solar-colonies-playtest.md` under the same date, the Seabed tab's in `docs/testing/global-commons-playtest.md`.

### Self-checks

| Line in `debug.log` | When | OK means | BROKEN means | Fallback |
|---|---|---|---|---|
| `TE_SELF_CHECK OK sr_powers_list country=… powers=N listed=N` | once a game, the first monthly refresh of a player in the race with 2 to 40 other powers | the Space Powers list holds every other power: `ordered_country` with `min = 0`, `max = 40`, `check_range_bounds = no` walked the whole field, so the Rivals lists, built the same way, do too | `listed` differs from `powers`: the walk stopped short (or went past) | go back to fixed slots filled one position at a time (`ordered_country` with `position = N`, the count checked first), as `sr_power_slot` / `sr_rival_slot` did before audit SPC-9 (git history), and draw them as rows again |

### Checklist

1. **Space Powers and Rivals as lists (datamodels of capitals, `Scope.GetState` then `State.GetCountry` on each item: new in this combination).** With three or more other powers in the race, Space Powers shows every one as a row, furthest along first, each with its name, its eight icons and its band; nothing reads "+N more". A milestone's Rivals lists every rival the same way, each with its bar, marker and band in words. If the rows are blank or show one power over and over, the accessor chain failed: go back to the slots (the self-check's fallback).
2. **The rows' hovers (`GetPlayer` inside an item's tooltip).** Hover a rival's row: its name, the estimate concept, the band and the marker, with figures, not blanks. Hover a power's name and its icons: third-person states and the achieved count.
3. **Before the first refresh.** On a save from before this change, or the first month of a milestone: Rivals reads "No other power is working on this milestone at the moment" until the next month, then the rows; Space Powers reads "listed from the start of next month".
4. **The tab's order (owner, 2026-10-27).** The tab opens with the running milestones, each with its overview, Mission Control and Rivals, then Space Powers, Orbit and How. The debris row shows once, in Orbit, not in the tab's Mission Control; the journal entry's own Mission Control still has it.
5. **Greyed buttons say why (`IsValidTooltip`, a break, `ExecuteTooltip`).** Hover a greyed Safe or Ambitious, Funding −/+, Emigration −/+ at its end, Launch with an empty reserve, Auto, a build-mix button: the requirements first, ticked or crossed, worded as requirements ("The fleet is not refitting"), never a raw trigger name; then what the button does.
6. **Concepts.** In the colonization tooltips, the concept names (Module, Space Fleet, Ship Role, Space Command, Drive, Launch Window, Colony Autonomy, Free Colony, Blockade, Integrity, Marines, Program Estimate, Colony Fleet, Anti-Satellite Strike) are links; the Defenses tooltip leads to Space Fleet, then Ship Role, then each role (Warship, Rapid Response Ship, Siege Ship, Assault Carrier, Tender) and Space Command. Each build-mix button's hover names its role as a link, and a plural link ("Siege Ships") reads right.
7. **Type sizes (17 rows, 20 headings, 16 overview).** Nothing elides at 100% UI scale in the overview (Safe and Ambitious now carry the weekly cost on a second line), the fleet and location rows, the module cells, the queue and the Colony Fleets rows. Note any "…" with the text it cut.

## The GUI audit backlog: colors carried inline (2026-10-27)

`unmarked_hover_audit` went into CI on 2026-10-27, and the Space Race's status words and figures with a hover took `default_format = "#tooltippable"` from their type, with their color moved inline into the loc or the generated row (`#R Blockaded#!`, `#v …#!`). On 2026-10-30 the owner retired the rule and the audit (`gui_style_guide.md` rule 3: vanilla underlines almost none of its hovers) and the Space Race panel lost its underlines; the colors stay inline.

1. **Colors without underlines.** On the Solar System, Colonies (People, Defenses) and Fleets views, look at a red status word (Blockaded, Occupied, Battle), a grey Ruined, a highlighted figure (a colony's people, a fleet's strength) and a plain one (Δv, supply). Each keeps its color (red, grey, the value color) with no underline, and its hover still opens. If a word shows cream, its inline color lost to the textbox's format: put the color back in the textbox's `default_format`.
2. **Approach tooltips.** Hover Safe and Ambitious on a running milestone: the line of framing, then the approach modifier's own lines (risk −50%, or progress +50%).

## The Space Program in the capital (2026-11-03)

The Space Program now stands in its owner's capital (`sr_space_program_site`, `space_race_triggers.txt`: `owner.capital ?= THIS`), for every country. It was the market capital of a market the owner led, so a customs-union member could never found one.

1. **Founding it as a customs-union member.** As a great or major power in another country's customs union, with Guided Missiles: Found a Space Program is possible, and the building appears in our capital, running Earth Orbit, and still stands two months later (the monthly `remove_invalid_buildings` sweep spares it).
2. **A market capital that is not the capital.** As the USA (market capital New York, capital Washington), found one: it stands in Washington. The build menu lists only the capital, and the greyed reason on other states reads "This state is our capital".
3. **Space Command's tie.** With two Space Commands of the same size after an annexation, the one in the capital stays.

## One report per loss, one notice per achiever (#448, listed 2026-11-12)

Two checks carried from #448 (the fixes of #441). Since 2026-11-06 a programme loss concludes the milestones it hits (the section below), but the report is still queued once (`sr_report_program_loss`), so the first check stands as it was written.

1. **One Silent Gantry for one loss.** Run two milestones (Suborbital Flight and Orbital Flight), then remove the Space Program (`event te_debug_space_race.1`, option l). Exactly one The Silent Gantry opens, about five days after the first entry fails, and it lists both milestones. Two popups: the entries' failures fell more than five days apart, or `sr_program_loss_report_queued` did not hold.
2. **Two named notices from a dotted list target.** `event te_debug_space_race.1`, option k: two other powers report Suborbital Flight. Fourteen days later two Eclipsed (`space_race_events.20`) open, each naming its own power. One popup, or a blank name: `add_to_variable_list`'s `target = scope:sr_achiever.capital` did not take the dotted chain (`sr_notify_milestone_achievement`); save the capital as a scope of its own first.

## An idle Solar System Colonization's approach (2026-11-06, #1472)

Solar System Colonization's entry stays open for its colonies after its programme stops, and its approach declarations now also need the programme billed (`sr_milestone_billed_solar_colonization`), as its cost and funding declarations already did.

1. **The approach goes with the programme.** Run Solar System Colonization on Ambitious beside another milestone, and note that milestone's pace. Switch the Space Program's colonization method off and wait a week: `sr_ambitious_approach` leaves the solar entry (hover its modifiers), the other milestone's pace falls by the +50%, and the solar overview reads Idle. Switch the method back on: within a week the modifier is back, and so is the pace.

## A milestone starting again after a programme loss (2026-11-06)

A lowered Space Program method or a lost building fails every milestone the launch complex can no longer carry (the failure outcome of each `je_space_race_<m>`; `docs/systems/mod_systems/space_race.md` → *Programme loss (`.76`)*). The engine deletes a concluded record three days later and never activates that type again (`docs/guides/scripting_best_practices.md`, "A finished record is deleted": the Colonial Empire's 1910 save), and nothing added a milestone back, so a refit ended it for good. Not seen in a save of our own yet: the second self-check below confirms or refutes it. A monthly pass now adds the entry back (`sr_reentry_monthly`, `common/scripted_effects/space_race_effects.txt`, run from `space_race_on_action` after the inactive-milestone cleanup) once the country has been due it for a whole month (`sr_reentry_due_<m>`, `space_race_triggers.txt`: no record of it, active or inactive, not decentralized, not a revolution's rebels, and the entry's own `is_shown_when_inactive` and `possible`, so the method can carry it again). It starts from zero: the progress lost at the failure stays lost (owner, 2026-11-06). Search `debug.log` for `sr_reentry` and `sr_closed_record`.

### Self-checks

| Name | What it checks | Where | If BROKEN |
|---|---|---|---|
| `sr_reentry` | `add_journal_entry` brings back a milestone the country has finished (no vanilla precedent re-adds a finished type; the Colonial Empire's `ce_reentry` asks the same question; unanswered on 2026-11-06, it read OK with `ended_before=yes` on 2026-11-12, so `add_journal_entry` does bring a finished type back; this check still confirms it for milestones). The failure cleanup marks the milestone closed, naming the country (`sr_closed_by_loss_<m>`). The pass marks each add, naming the country, and the next monthly pass reads the mark before it can add again: OK when the entry is running (active with `sr_active_<m>`), BROKEN when it is not though the country is still due it. Judged only with both marks naming the country, so a save from before this change (its milestones closed with no mark) gets the add and no verdict. Once a game for each verdict. | `TE_SELF_CHECK OK|BROKEN sr_reentry milestone=<m> country=…` in `debug.log`, a month after the add | `add_journal_entry` cannot bring a finished type back. Stop the milestones concluding on a programme loss: drop each failure outcome, so the entry deactivates instead (`can_deactivate = yes`, and its `possible` requires the method), keeping its record, which the engine re-activates itself (proven: the Map Room, `journal-map-modes-playtest.md` item 5); have the monthly cleanup (`sr_cleanup_inactive_space_race_milestones`) queue `.76` for a milestone whose method is gone; retire the pass. |
| `sr_closed_record` | The bug itself: a milestone closed on a programme loss never comes back by itself. OK at an add to a country with the closed mark: the method has carried the milestone for a whole month (at least two of the engine's fortnightly updates) and the country holds no record of it. BROKEN when a milestone with the mark is running again and the pass did not add it. A revolution's winner drops its marks (it holds fresh records), and "running" needs `sr_active_<m>`, which the failure cleanup removed, so a concluded record not yet deleted never reads as running. Once a game for each verdict. | `TE_SELF_CHECK OK|BROKEN sr_closed_record milestone=<m> country=…` in `debug.log`, at the add | The engine re-activates a concluded milestone: the pass is idle (its record tests stop it), so nothing breaks. Correct "A finished record is deleted" in `scripting_best_practices.md` for this case and retire the pass. |

### Checklist

1. **A lost building.** As a great or major power running Suborbital Flight (or Orbital Flight), push it to 90% (`event te_debug_space_race.1`, option a), then remove the Space Program (same event, option l). Within about nine days The Silent Gantry fires and lists the milestone as closed; the entry is gone from the journal. Found a Space Program again (the decision). Within two months the milestone is back in the journal at 0%, funding 1 and Standard, and `debug.log` has `TE_SELF_CHECK OK sr_closed_record milestone=suborbital` (at the add), then `TE_SELF_CHECK OK sr_reentry milestone=suborbital` a month later. If it is back within a month of the decision with no `sr_closed_record` line, read `TE_SELF_CHECK BROKEN sr_closed_record`: the engine brought it back itself.
2. **A refit.** Running the Moon Landing (Moon Mission), switch the Space Program to Earth Orbit in the building panel: Program Discontinued fires and lists the Moon Landing (and the Deep-Space Probe if it ran). Switch back to Moon Mission (or take Begin the Moon Mission): within two months the Moon Landing runs again from 0%, and the landing-site choice is not asked a second time (`sr_moon_landing_choice_made`).
3. **One entry, not two.** Drop below major power while a milestone runs (it deactivates and keeps its record, as before), then regain the rank: the milestone comes back within two weeks, as before, with no `sr_reentry` line and one entry in the journal. Two entries: the pass added on top of a record; its `has_inactive_journal_entry` test did not hold.
4. **Colonization without a colony.** With no colony yet and Solar System Colonization running, lower the method below Solar Colonization: the programme closes (its whole staged fleets are kept, `sr_launch_banked_fleets`). Raise it again: within two months the programme runs again, and its next launch month restores the banked fleets.
5. **The AI.** In an observer game into the 2000s, note any `TE_SELF_CHECK` line for `sr_reentry` or `sr_closed_record`: an AI that refits its Space Program down and back up should get its milestones back the same way.

## First and later completion outcomes (2026-11-12, #1433)

Each milestone from Suborbital Flight to the Interstellar Probe has two completion outcomes, first and later, ahead of the failure outcome (`je_space_race.txt`; `docs/systems/mod_systems/space_race.md` → *"The First" Bonus*). Offline checks cover the script; these need the game.

1. **The panel.** Open a running Suborbital Flight before anyone has finished it: the outcomes list reads First into Space, Edge of Space Reached, then the failure. Each shows its trigger (the goal, then "No other country has achieved this milestone yet" or "Another country has already achieved this milestone") and its reward modifier under its effect header. The first outcome's trigger line is met and the later one's is not.
2. **First.** Finish it first (`event te_debug_space_race.1` to push progress): the entry concludes through First into Space, the concluded page reads "... ahead of every other country", and the reward is `sr_first_suborbital`.
3. **Later.** In another game, or as a second power, finish a milestone another country has already finished: the entry concludes through the later outcome with the old conclusion text, and the reward is `sr_<m>`.
4. **A tie.** In an observer game, if two powers finish the same milestone on the same update, note which outcome each concluded through and which reward each holds. Expected: only one holds `sr_first_<m>`, whatever the outcomes say. If both concluded through first, the second's concluded page claims a first it did not win (its reward is still the later one); record how often, so the owner can judge whether that is worth a fix.


## The AI's Space Program budget (2026-11-15)

An AI country's Space Program now runs the dearest mission whose bill is within 10% of its government's fixed income, is stepped down after six monthly reviews over 20%, drops to Earth Orbit in default or under the bankruptcy modifier, and waits five years after a step-down before it climbs again; a fifth production method group, Mission Limit, holds the engine's own method AI to that ceiling, and a mission the engine moves past it anyway is stepped back at the next monthly review. Since 2026-11-16 (owner) a milestone past 75% holds the six-month step down while its progress can move, for at most three years past the six months, an AI that can't pay even for Earth Orbit for a year pulls its program down, founding takes the same means test, and no panel shows the Mission Limit row (`docs/systems/mod_systems/ai.md` § Space Program Mission Budget). `test_ai_space_mission_budget.py` covers the script; these need the game.

### Self-checks

| Name | What it checks | Where | If BROKEN |
|---|---|---|---|
| `sr_ai_mission_ceiling` **Read BROKEN 2026-12-13, a false alarm** (the owner's game of 2026-12-13, 1968.5.2: the Netherlands' program on Any Mission at two reviews with `ceiling_set` 1. The saves show it at level 0, under construction, on 1968.4.1 and 1968.7.1, and on the Earth Orbit ceiling on 1969.1.20, five weeks after it opened, beside Germany's, also on Earth Orbit. Script's `activate_production_method` does not hold on a building not yet built. The check now judges only a program at level 1 or more, and its BROKEN marker is `sr_ai_mission_ceiling_broken_logged_2`, so a game that logged the false alarm can still log a real one.) | Two engine facts the ceiling rests on: script's `activate_production_method` moves a government building onto a ratcheted Mission Limit method and the mission the pass picks, for the AI, and the switch stays; and the engine's method AI (`most_productive`) then climbs no mission past the ceiling, nor moves the ceiling. BROKEN when the ceiling the pass set last month is not the active one, or the program runs a mission past that ceiling or cheaper than the pass set (the line gives `ceiling_set`, `ceiling_active`, `mission_set` and `mission_now` as tiers 1 to 6, 0 for Any Mission; a dearer mission within the ceiling is allowed, since a country that researches a mission's technology between reviews may climb to it), or when a program the pass has set is still on Any Mission at two reviews in a row (the switch onto a ceiling never took). OK after twelve monthly reviews in which both held while the country's technology allowed a dearer mission than its ceiling, so the engine's AI had something to climb to. OK can't tell "the engine respects the ceiling" from "the engine did not try to climb in those twelve months", and the mod lowers the AI's chance to reconsider a method (`PRODUCTION_METHOD_CHANCE_TO_CHANGE = 0.05`, vanilla 0.1). That is accepted because the engine does climb under `most_productive`: in the 1958 save nine AI programs had reached Solar Colonization, seven of them in countries that never ran a milestone. Once a game for each verdict. The lines also print `fixed_income`, the bill, its share, the throughput modifier read at country scope and the billed funding levels: set `fixed_income` against the country's budget panel once (it should leave out the investment pool's transfer), and note whether `throughput_modifier` reads 0. | `TE_SELF_CHECK OK|BROKEN sr_ai_mission_ceiling country=…` in `debug.log`; OK a year or more into a game with an AI program held below its technology | `mission_now` above `ceiling_set` with the ceiling in place: the engine's AI ignores `unlocking_production_methods` for its own picks. The rule still holds a month at a time, since the pass steps a mission past its ceiling back at the next review (`sr_ai_mission_held_tier`), with no five years' wait. Each climb between reviews then costs up to a month of the dearer mission's bill, and a milestone that mission started in that month fails at the step back with its progress (a Program Discontinued report, which the AI doesn't see); the switches cost no retooling, since the building uses no construction. The gate then does nothing for the AI, so remove it to spare players the row: the Mission Limit group from `building_space_program`, the missions' `unlocking_production_methods`, the ceiling setter (`sr_ai_mission_set_ceiling`) and the self-check's ceiling reads, keeping `var:sr_ai_mission_ceiling` as the pass's record. `mission_now` below `mission_set`: the engine's AI moves the mission down, or the switch did not stay; read which from a second save a month on before changing anything, since the pass and the engine would then fight over it every month. `ceiling_active` 0 at two reviews, or `ceiling_active` differing from `ceiling_set`: script can't move the ratcheted group. Give each ceiling `unlocking_production_methods = { pm_sr_mission_ceiling_none <itself> }` (Any Mission reachable again), and if that fails too, remove the gate as above. |

The AI telemetry probe (#1848) counts every production method change into its owner's `n_pm` (the `TE_AIP S N1` lines), so the pass's switches show there: one or two at a step (the mission and the ceiling), and two a month for a program the engine keeps climbing past its ceiling (the climb and the step back).

### Checklist

1. **An existing save.** Back the save up first. Load a save from before this change with a Space Program running Moon Mission or higher, the player's or an AI's, and open the building's panel before unpausing: expected, the mission unchanged. The Mission Limit group is hidden from every panel, so read it from the save: `scripts/analysis/save_world_report.py buildings --type building_space_program --offline <save>` should show the program on Any Mission (`pm_sr_mission_ceiling_none`). Check again about a week into play, since the engine may re-check methods on the first tick, and the milestone entries notice a lost mission only on their four-day update. If the group is missing or a mission has dropped, quit without saving: the engine did not give the existing building the new group's default, and every running program above Earth Orbit would lose its milestones. Report it before playing that save on. The engine gave existing programs the defaults of the last two groups added to the building (#1002's Debris Removal, #1157's Module Fabrication, in the owner's saves), so this is expected to pass. A new game is not exposed.
2. **A player's program.** As a great or major power with Cislunar Infrastructure, found a Space Program: no Mission Limit row in the building panel, the Buildings panel's type row, the construction panel or the goods-by-state card, and every mission your technology allows can be picked from the panel and the decisions as before. Your funding buttons are unchanged. An AI rival's program shows no Mission Limit row either.
3. **The observer run.** In an observer game into the 1950s, at a few dates, run `scripts/analysis/save_world_report.py buildings --type building_space_program --offline <save>` and note each AI program's mission and Mission Limit ceiling, with the country's `country_building_budget` government goods for `building_space_program` against its revenue. Expected: no AI program on Any Mission, none above its ceiling, and none paying more than about 20% of its own revenue for long, beyond Earth Orbit in a country that can't afford even that. Note any AI country whose program steps down and climbs again more than once a decade, and how often its funding buttons move.
4. **The self-check.** Note any `TE_SELF_CHECK` line for `sr_ai_mission_ceiling` in that run's `debug.log`.
5. **A colony holder stepped down.** In the observer saves, find an AI country that holds a colony (`sr_colony_count` above 0) and whose mission the pass stepped down, or sent to Earth Orbit in default or bankruptcy. Expected: its Solar System Colonization entry still open, with its progress where it stood (`sr_progress_solar_colonization`) and no new colony founded; its colonies still held, still getting settlers and modules (their contact dates, `sr_site_contact_<world>`, within the last year unless the colony is full or the country is in default); and their autonomy near where it was. Note any holder whose colony autonomy climbs toward 50 after a step down, with its people, distance and war state.
6. **The milestone guard.** In the observer saves, find an AI program over 20% of its revenue whose mission carries a running milestone past 75% (`sr_progress_<m>` against the milestone's goal). Expected: the mission held while the milestone runs and its progress moves (`sr_ai_mission_over_months` at 6 or more, rising a month at a time), and stepped down at the first review after it completes, fails or stops moving (the country out of the global top three), and at the latest when `sr_ai_mission_over_months` reaches 42. Note any program still held past 42, and any held program whose progress stood still between two saves a year apart.
7. **A program pulled down.** Note each `TE_SR_AI_PROGRAM demolished` line in `debug.log`: the country, its fixed income and the Earth Orbit bill (expected over a fifth of it). In a later save, that country has no Space Program, and founds or builds none within five years (`sr_ai_program_demolished`), nor while Earth Orbit would be over a tenth of its income. A colony holder among them keeps its colonies until the autonomy ask, where it most often keeps a colony under a charter and otherwise lets it go as a free colony (`space_race_events.94`'s weights: 80, 61 and the garrison's 5 at peace); note which it picked. Note any AI country that builds a program it can't pay for, since the build menu's means test (`can_build_government`) is what stops the engine's construction AI.
8. **A revolution after a pull-down.** Variables pass to a revolution's winner, which continues the nation, but nobody has checked that a timed one keeps its countdown. In a save where a country whose program was pulled down within five years has had a revolution won, read the winner's `sr_ai_program_demolished`: expected present, with the expiry it had before (five years from the `TE_SR_AI_PROGRAM demolished` line's date). If it is gone, the winner may found a program at once, still only with Earth Orbit within a tenth of its income: harmless, note it. If it is there with no expiry, or a fresh one, the fallback is to store the date instead, a `sr_ai_program_demolished_until` of `te_history_month_index` plus 60 that `sr_ai_may_found_space_program` compares.

## Hulls or marines waiting for personnel (2026-12-03, play-test notes S1)

Full Colonies, a player with a Space Forces Base, a fleet and an assault carrier. Fill the personnel to exactly the
capacity first (the Crewed cell at a green 100%), then build more hulls or bring a carrier with room home to Earth.

### Checklist

1. **The alert.** At the next month's close, a yellow "Hulls or Marines Wait for Personnel" on the top bar, the Space
   Command's crewman as its icon, framed by the round button's rim and yellow tint (not covering them). Its hover has no
   figure. A click opens the Timeline Extended window's Space Race tab on Fleets, with Space Command unfolded.
2. **It goes.** Launch the reserve with room to crew all of it, or add Space Forces Base levels until the hulls and the
   marines are filled: the alert goes after the Launch click at once, and otherwise at the next month's close.
3. **The red Reserve figure.** While hulls wait, the Space Command's Reserve figure is red, and its hover's "await crews"
   count matches; with none waiting it reads in the usual color.
4. **The red marines figure.** A fleet at Earth with room for marines while less than a battalion of personnel is spare:
   its card's marines figure (now/full) is red, in the same place and size as the usual one, and so is the one in the
   Fleets window. Away from Earth, or full, it reads in the usual color.

## The Moon's and Mars's people, and the Marines concept (2026-12-03, play-test notes S2)

Full Colonies, a player with colonies on the Moon or Mars (two or more on one world shows the sum).

### Checklist

1. **The map's hovers.** Hover the Moon's and Mars's columns on the system map: below the name, "Our people on the
   Moon, at our colonies there not occupied:" and a whole figure with thousands separators, the sum of the colony
   pages' people there. Other locations show no such line.
2. **The colony page.** On a Moon or Mars colony's page, the Defenses' Marines tile reads the marines, then in grey the
   world's people ("412K on the Moon"; under 1,000, the whole number), not elided. Its hover is the usual marines text,
   then the people line and the battalions a hold of them all would take. A colony on another world shows neither.
3. **Occupied.** With one of the world's colonies occupied, its people leave the figure.
4. **The concept.** Hover Marines anywhere it is linked: after the Training Grounds sentence, the garrison (2
   battalions, 12 months, −25 autonomy written as 25, ten years) and the hold (100 autonomy, a battalion for every
   100,000) read as figures, no raw brackets.

## Whole hulls, and supply shortfall as damage (2026-12-05)

Full Colonies. The owner's save of 2031-11-13 (fleet I: 86.755 rapid response; fleet II: 0.675 assault carriers, read
as "0 / 0") is the case to load first.

### Checklist

1. **The save's fractions.** A month after loading, fleet I reads 86.7 (or 86.8) of 87 rapid response and fleet II 0.6
   (or 0.7) of 1 assault carriers: the hulls are whole, the rest damage. Docked at Earth with Space Command running,
   both repair to 87.0 / 87 and 1.0 / 1 within a few months and stay there (no "86.9 / 87" left for good).
2. **Out of supply.** Send a fleet on a trip longer than its supply. Once the supply reads 0, each role's figure now
   falls by 5% a month while its figure at full holds, and no Spacers are booked dead for it (the Personnel hover's
   year's dead don't rise). Back at a dock, it repairs to full.
3. **Launches.** With the yards building a fraction of a hull a month, the Reserve figure rises one hull at a time,
   Launch greys ("The reserve holds hulls") until a whole hull is built, and the fleet it joins gains whole hulls only.
   With personnel for one hull and two roles waiting, one hull goes up, not none.
4. **Battles and Transfer.** After a battle, every role's figure at full is whole; a Transfer of a damaged role leaves
   both fleets with whole figures at full, and the same total. Two battles of the same fleets lose different numbers of
   hulls (each cut rolls for its share), about half the strength lost on average. Look in `debug.log` for script
   errors at `sr_fl_cut_role`'s `random`, whose chance reads a named value (`sr_fl_wreck_chance`).
5. **Strength to a tenth.** A damaged fleet's figures read now to a tenth beside whole figures at full ("86.7/87",
   "0.6 / 1"): the card's gauge, brief and role cells, the Fleets window's tiles, gauge and list, Fleet Destination,
   Transfer's rows and the Ships hover. A role of one damaged hull keeps its icon lit. Nothing is cut off at the
   panel's widths, the Fleets window's list (44 pixels) above all.

## Ground-to-Orbit Batteries, one level a state (2026-12-08)

The owner, 2026-12-08: "Cap surface to orbit guns (one per state?)". The battery has `has_max_level`, and
`base_values` gives every state `state_building_orbital_defense_battery_max_level_add = 1`.

### Checklist

1. **The cap.** With Space Militarization, queue a Ground-to-Orbit Battery in a state: one level builds, and the
   build button then greys in that state with the engine's max-level reason. Another state takes its own.
2. **The modifier's line.** The state's modifier list, or the building's max-level hover, reads "Ground-to-Orbit
   Battery Max Level +1", not a raw key.
3. **Old saves.** A save with a state holding two or more levels keeps them (the engine doesn't remove levels over a
   cap); its build button stays greyed. Say if the engine does something else.
4. **The AI.** An AI country at war in space builds at most one a state, spread over its states.
