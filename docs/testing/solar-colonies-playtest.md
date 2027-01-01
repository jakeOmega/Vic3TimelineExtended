# Solar colonies play-test checklist

What the next play-test of the colony record (slices 0 and 1 of the solar colonization scope:
`docs/superpowers/specs/2026-10-25-solar-colonization-holders-and-cession-design.md`) should look at. In-game checks
don't gate the merge (CLAUDE.md, "In-game checks"): where the build rests on an engine fact nobody has verified, it
ships the preferred version with a `TE_SELF_CHECK OK|BROKEN <name>` line in `debug.log` and names its fallback below.
Grep `debug.log` for `TE_SELF_CHECK` first, then for `TE_SR_SITES` (the record's own lines).

The console is `event te_debug_space_race.2` (log every world's record, claim the first free world, give our first
colony away as Cede Colony would, release our first colony, run the monthly step). `event te_debug_space_race.1`
still reaches the milestones.

## Self-checks

| Line in `debug.log` | When | OK means | BROKEN means | Fallback |
|---|---|---|---|---|
| `TE_SELF_CHECK OK site_dead_holder <world>: …` | once a game, the first month a world's holder is no longer alive | which guard caught the dead holder: `exists` on the stored country, or `is_country_alive = no` on a stored country that still exists. Either is fine; record which | `TE_SELF_CHECK BROKEN site_dead_holder <world>: the heir did not take it`: the transfer to the capital region's owner left the dead holder on the record | if neither guard catches it (the world stays on a dead holder, no line), store the holder's tag as well and compare tags (`c:<TAG>` and `exists`) |
| `TE_SELF_CHECK OK/BROKEN site_receiver_entry: …` | once a game, 70 days after a country without the Moon Base and Mars Landing received a colony | it holds Solar System Colonization and the colony | it has no entry (the engine did not activate its inactive copy, or `add_journal_entry` failed for one with no record; the add skips a copy since #1416) or lost the colony | put a received colony's modifiers on the country instead of the entry for a country that cannot hold the entry (the entry's declarations would need a country copy) |

## The record

5. **Revolutions.** A holder whose revolutionaries win: its worlds are the winner's on the day of the win (not a month
   later), and the winner's Our Colonies lists them.

## Cede Colony and the rule (slice 1)

| Line in `debug.log` | When | OK means | BROKEN means | Fallback |
|---|---|---|---|---|
| `TE_SELF_CHECK OK/BROKEN cede_colony_input: …` | once a game, the first Cede Colony that enters into force | the article's input building type named a world the source held, and the world moved | no world matched: `input_building_type` did not read back, or `scope:input = bt:<type>` / `?= bt:<type>` does not compare building types | one article per body group with a `quantity` and the receiver picking the worlds in an event, as the seabed lease (scope § 6.1's fallback) |

7. **The AI.** In an observer run past the first colonies, an AI holding a colony with no space programme (an heir's)
   offers it; AI powers in the race ask for colonies; neither spams the treaty screen.

## Targets, colony fleets and settlers (slices 2 and 3)

Design: `docs/superpowers/specs/2026-10-25-solar-colonization-population-and-transit-design.md`. The console is
`event te_debug_space_race.3` (log our fleets, the fleets bound for each world and every colony's people; send a fleet
now; land every fleet now; emigration on High and this month's settlers now; fill our colonies to half their room).
Grep `debug.log` for `TE_SR_FLEETS` and `TE_SR_SETTLERS` after option a.

| Line in `debug.log` | When | OK means | BROKEN means | Fallback |
|---|---|---|---|---|
| `TE_SELF_CHECK OK colony_fleet_arrival world=<index> flown=<months> …` | once a game, the first fleet that lands in its arrival month | the global step landed it in its month; `flown` should be the transit `docs/engine/launch_windows_report.md` gives its body and drive for its departure month | `TE_SELF_CHECK BROKEN colony_fleet_arrival … late=<months>`: a fleet landed two or more months after its month, so the step missed it | land fleets from the entry's monthly pulse as well, for the country's own slots |
| `TE_SELF_CHECK OK/BROKEN emigration_batch before=… after=… sent=…` | once a game, the first month a country sends settlers | the states taken from lost at least 90% of what was sent between them (colony people design § 6.3: every state gives in proportion to its people) | they lost less: the strata filter removed fewer people than asked, or `state_population` reads the change only on the next tick, as it does after `kill_population_percent_in_state` (scripting_best_practices § "`state_population` Doesn't Fall Until the Next Tick"); then read a state's people a month on | if the states' people fall by the batches |

## Colony modules and Extraplanetary Base room (slice 4)

Design: `docs/superpowers/specs/2026-10-25-solar-colonization-modules-and-bases-design.md`. The console is
`event te_debug_space_race.4` (log every colony's modules and caps; fill our fabrication stock; queue one of each
module at our first colony and fabricate now; land our shipments now; recompute our Extraplanetary Base room). Grep
`debug.log` for `TE_SR_MODULES` after option a.

| Line in `debug.log` | When | OK means | BROKEN means | Fallback |
|---|---|---|---|---|
| `TE_SELF_CHECK OK/BROKEN module_fabrication country=… points=…` | once a game, a month after a Space Program first runs a fabrication method at half staff or more | the method's `country_sr_module_fabrication_add` reaches its country | the country has no points: the secondary group's workforce-scaled country modifier does not reach it | give the points from script instead: `sr_mod_fab_rate` reads which method the Space Program runs (`sr_mod_fabrication_runs`) and its occupancy |
| `TE_SELF_CHECK OK/BROKEN ebase_mix country=… read=… want=… buildings=…` | once a game, the month after a country under Simple or Full Colonies first has an Extraplanetary Base with a Tech-Critical Metals mix of 1.5% or more either way (ground types design § 5.3), read before that month's refresh strips anything, on a mix at least two days old; a month later again while some base buildings match and some don't (one no refresh has reached yet) | every base building's `modifier:goods_output_tech_metals_mult` is the base's mix, `var:sr_ebase_mix_tech_metals` / 100 (`want`), within 0.001 (OK: `buildings` counts them; BROKEN: none matches, `buildings` counts them, `read` is one's figure): `sr_ebase_mix_tech_metals_bonus` / `_penalty`, added to the building at `multiplier = root.var:sr_ebase_mix_tech_metals_units`, reach its output | `read` 0: the unit modifiers never reach the building (`add_modifier` on a building, or the multiplier through `root.var:`); another figure: the multiplier or another line is off | for 0, apply the mix as `goods_output_<good>_mult` on the base's state instead (it reaches only the state's producers of the good), or set the multiplier from a local read in country scope; for another figure, read the building's output tooltip |

7. **The AI's bases.** In an observer run under Simple Colonies, AI countries without colonies stop building
   Extraplanetary Base levels at 10 (none queued past it), and private investors in a player's country stop at the
   player's room; the player can still build past it.
9. **Cession.** A colony ceded with modules keeps them; a module on its way when it was ceded lands for the new holder.

## Autonomy, free colonies, abandonment and colony life (slice 5)

Design: `docs/superpowers/specs/2026-10-26-solar-colonization-free-colonies-design.md`. Simple Colonies is now the
Space Race rule's default. The console is `event te_debug_space_race.5` (log every world's autonomy, freedom and ties;
set our first colony's autonomy to 80; let our first colony go; supply every free colony; full ties with every free
colony we supply; ask whether to abandon our first colony). Grep `debug.log` for `TE_SR_AUTONOMY` after option a, and
for `TE_SR_SITES <world> is a free colony`.

| Line in `debug.log` | When | OK means | BROKEN means | Fallback |
|---|---|---|---|---|
| `TE_SELF_CHECK OK/BROKEN colony_evacuation before=… after=… sent=… match=…->… left=…` | once a game, the first time a player brings a colony's people home (Abandon, then Bring them home) | `create_pop` made the evacuees in the capital (or, if it holds Promethean pops, the most populous state without them) as the placeholder culture `promethean`, and `change_pop_religion` / `change_pop_culture` turned them into the capital's largest pop's religion and culture: that state's people of that culture and religion (`match`) grew by at least 90% of them and `left` is 0 | `match` grew less, or `left` is above 0. The state's own growth (`before`/`after`) tells them apart: no growth means `create_pop` made fewer or none at run time, or `state_population` reads the change only later; growth without `match` means a conversion failed or lands only later (`left` above 0: the culture; `left` 0: the religion, or loops that didn't see the new pops) | if the pops show the right culture and religion a few days later, nothing to do; if a conversion fails, the evacuees stay Promethean or atheist: convert them by a different route, or drop the batches; if `create_pop` fails, the evacuees are lost, as a release always lost them: drop the batches and say so in Bring them home's tooltip |

## Fleets, Space Command, combat and seizure (slice 6, parts 6a and 6b)

Design: `docs/superpowers/archive/specs/2026-10-26-solar-colonization-fleets-design.md` (§ 22 records what was built and where
it departs). Everything here needs the Space Race rule at Full Colonies; under Simple Colonies and Races Only none of
it shows. The console is `event te_debug_space_race.6` (log our fleets and every location's forces; 100 strength of
each role at Earth; land our fleets now; fill propellant and supply; our fleets' drive one up; our first colony's
integrity to 0; this month's combat now; occupy our first colony by our strongest enemy, or return it; start an
interdiction; fill the reserve; an enemy fleet at Earth). Grep `debug.log` for `TE_SELF_CHECK`, then `TE_SR_FLEET`, `TE_SR_LOC` and `TE_SR_COMBAT`.

| Line in `debug.log` | When | OK means | BROKEN means | Fallback |
|---|---|---|---|---|
| `TE_SELF_CHECK OK/BROKEN ship_construction country=… rate=…` | once a game, a month after a Space Command first runs at half staff or more in a state its owner controls | `sr_sc_rate`, the sum of `modifier:state_sr_ship_construction_add` over the states its owner controls, reads above 0: a production method's workforce-scaled `state_modifiers` reach the state | it reads 0 | compute the rate in script, level × occupancy × the method's rate by `has_active_production_method`, and state the rates in the methods' descriptions |
| `TE_SELF_CHECK OK/BROKEN fleet_upkeep_line country=… units=… robotics_mult=… telephones_mult=… software_mult=… want=…` | once a game, the month after a Space Command first carries the upkeep with units above 0 (Space Race UI pass design § 10) | the building's Robotics, Wired Telecommunication Gear and Software input multipliers are each 9 × its units: the newly registered mults reach the building (that they multiply the unscaled line is item 2's tooltip read) | one reads 0 (unregistered, or not on the building) or another figure (other lines reach that input) | for 0, check the `goods_input_<good>_mult` with `/modifier-search`; for another figure, read the building's input tooltip and compare the six goods' lines |
| `TE_SELF_CHECK OK/BROKEN fleet_leg location=… drive=… leg=… flown=…` | OK once a game, on the first fleet that lands on an 8th, 15th or 22nd having flown its whole leg (never an old save's converted fleet or the console's landing); BROKEN once, if any fleet lands four ticks (a month) or more late. A dead mid-month clock leaves fleets at most three ticks late, so only `fleet_clock` shows the mid-month ticks run | `flown` equals `leg`, in ticks of the fleets' clock (four a month): the quarters `docs/engine/launch_windows_report.md` gives that leg and drive | the clock missed an arrival | read `fleet_clock`; land fleets from the country pulse as well |
| `TE_SELF_CHECK OK/BROKEN fleet_clock last_quarter=…` | once a game each way, on a 1st when last month's clock was queued on a power (`sr_fl_clock_power`, the same country, not a revolution's winner) that lived through the month (2026-11-25 design § 1.6) | `last_quarter` is 3: the 22nd's hidden tick event (`space_race_events.120`-`.122`, queued with `days = 7/14/21` on one fleet power) fired; it is noted before the rules are read, so a rule switched off and on again doesn't count | the 22nd never ran on a power still alive | queue the three ticks on every fleet power (`sr_fl_clock_queue`); the guard in `sr_fl_tick_step` keeps each tick once |
| `TE_SELF_CHECK OK/BROKEN fleet_battle location=… steps=… ended=…` (OK) / `… fire=… strength=…` (BROKEN) | once a game each way (2026-11-25 design § 2.10) | a battle settled within its tick: a unit broke or was destroyed inside the ceiling of 60 steps (`sr_bt_max_steps`; an even fight takes about 14) | the ceiling was reached with units still paired whose fire is at least half their strength: the steps didn't settle a real fight | raise `sr_bt_k` (0.05) or `sr_bt_max_steps`; `test_space_fleet_battle.py` runs the loop in fixed point |
| `TE_SELF_CHECK OK fleet_pursuit location=… steps=… run_down=…` | once a game, OK only (2026-11-25 design § 6.5) | a broken fleet stayed in the battle as a faster pursuer's target and was destroyed inside the ceiling of 60 steps: the engine kept a broken fleet in the loop and paired it by pace | no BROKEN of its own: never seeing OK after a pursuit (a faster fleet with Pursue on beside a broken enemy that got away) is the failure; a pursuit the ceiling cuts short with real fire is `fleet_battle`'s BROKEN, the pursued fleet counted at three-quarters of its fire | remove `sr_bt_paired`'s two pursuit branches and keep `sr_fl_bt_apply_at`'s `remove_variable = sr_fl_<n>_bt_in` on a break (pursuit off, the battle as before); `test_space_fleet_battle.py`'s `PursuitTest` runs the loop in fixed point |
| `TE_SELF_CHECK OK/BROKEN xfer_step_scope … slot=… role=… [amount=…]` | once a game, the first − or + clicked in a fleet's Transfer popup | the step code, the third chained `AddScope` (`scope:step`, after `op` and `pick`), reached `sr_fleet_xfer_step_sgui`; `slot` is the fleet's slot, `role` the row's code (1 warships … 6 marines), `amount` the figure after the click | no step code matched: the third scope didn't arrive, and the amount didn't move. **No line at all** after a click means `op` or `pick` didn't arrive (no case of `sr_fl_by_op` or `sr_fl_xfer_step_at` matched) or the button never ran | for BROKEN, pass two scopes: `pick` = role × 100 + step code, decoded in `sr_fl_xfer_step_at`; for no line, check the button's `enabled` and the Into buttons, which use `op` and `pick` too |

**What checks itself, and what needs a hand.**

- **Logged with no input:** start a game at Full Colonies and grep `error.log` and `debug.log` for the new files
  (`sr_fleet*`, `sr_fleets_generated*`, `space_race_events.txt`, `covert_operations.txt`): script errors in them show at
  load. `ship_construction` logs by itself once any country has run a Space Command at half staff for a month: an AI
  space power in an observer run, or you. Its first form fired on 2026-10-31 and printed nothing (its `rate=` read
  `THIS.MakeScope.ScriptValue`, which `debug_log` drops the line for); the fixed line's marker is
  `sr_sc_checked_v2`, so a save that already ran the old one checks again.
- **Logged after one action:**
  - `fleet_leg` logs on the first fleet that lands, so send one (AI fleets seldom leave Earth outside a war).
  - `fleet_clock` logs on the second 1st after the first fleet power appears: any Full Colonies game with a Space Command.
  - `fleet_battle` logs on the first battle: console options o and b at Earth, then i.
    **Seen OK 2026-11-25** (harness session on a copy of the owner's June 2043 save, build `1e902f0d4` as a side
    mod): a setup put 100 warships of Aceh and 50 of the Aceh White Army, at war, at Mars and ran `sr_battle_at`.
    `TE_SELF_CHECK OK fleet_battle location=3 steps=11 ended=1`; the White Army broke at 23.96 and stayed (no dock in
    reach), Aceh kept 89.57; neither AI switched to Avoid (no Space Command). The same fleets placed without a battle
    were fought by the July 1 monthly step with the same figures, and the July 7 hidden tick advanced
    `sr_fl_tick_now` to month × 4 + 1. Not seen: the pace escape and an AI with a Space Command choosing Avoid, a
    player's Engage / Avoid button, a broken fleet's retreat to a dock, the batteries' weekly fire.
  - `fleet_pursuit` logs on the first fleet run down in pursuit: item 24.
  - `TE_SR_FLEET` and `TE_SR_LOC` are console option a's.
  - `TE_SR_COMBAT` lines log every occupation, liberation, seizure and destruction as it happens.
- **Set up by hand and read by eye:** steps 1 to 22 below. Console option b gives a fleet, h and i force an assault
  and a month's combat, and j an occupation, which shortens most of them.

10. **The AI.** In an observer run with Full Colonies: AI space powers in the top three build Space Command (a few
    levels, never in default or with a negative income), garrison their colonies under Full, and bring fleets home
    short of supply or propellant.
21. **Revolutions.** A fleet power whose revolutionaries win: the winner has its fleets the same day, and a world the
    old government occupied stays occupied by the winner.

## Interdiction, the AI's offence and the outer-space convention (slice 6, part 6c)

Design: the fleets design's §§ 12–14 (§ 23 records what was built and where it departs). Full Colonies, as for 6a and
6b. Console option m of `event te_debug_space_race.6` starts an interdiction with our first fleet that may make one.
No new self-check: the script sees everything here, and the two engine questions (the war goal's scopes, the AI's
choices) are read by eye. `TE_SR_COMBAT interdiction begun …` lines log each interdiction, one for each side.

6. **Cede Colony's war goal against an interdictor (engine read).** As the target, within five years: start a play
   against the interdictor with Cede Colony as a war goal. The war goal's infamy reads 0, with the line "They
   interdicted our colonies in peace". The same war goal against anyone else, or against the interdictor after five
   years, costs its 10. If it reads 10 against the interdictor, the war goal's `infamy` block doesn't see
   `scope:target_country` or `root` as vanilla's Money Transfer reads them: record it, and fall back to halving the
   article's AI score instead (plan C1.3).
9. **The AI attacks at war.** In an observer run, or at war with an AI fleet power that outmatches us somewhere within
   a year's flight: once a month at most it sends one docked fleet to the nearest location with an enemy colony where
   it is at least 1.5 times the enemy's fleets and Defences there. On arrival it closes in on the colony with the most
   people and modules (if its marines exceed the garrison and militia) or stands off and blockades. It never toggles
   Destroy, never attacks a free colony and never picks Interdict. It brings the fleet home when short of supply or
   propellant, or when the enemy's fleets there outmatch it.

## Earth orbit: the ground reserve, batteries, Earth's blockade and fire support (slice 6, part 6d)

Design: the fleets design's §§ 5.1, 14 and 15 (§ 24 records what was built and where it departs). Full Colonies,
which is now the Space Race rule's default for a new game; a save keeps its own setting. Console options of
`event te_debug_space_race.6`: n fills our ground reserve (100 of each role), o has the strongest country at war with
us put a fleet of 100 of each role at Earth (with none of ours there, a blockade).

| Line in `debug.log` | When | OK means | BROKEN means | Fallback |
|---|---|---|---|---|
| `TE_SELF_CHECK OK/BROKEN battery_sweep sweep=… low_before=… low_after=… high_before=… high_after=…` | once a game, a month after a country at peace first runs Ground Lasers at half staff or more in a state it controls | the world's debris step took a sweep, the low pool fell by all of it (or to 0) and the high pool didn't move | the low pool fell by less, the high pool moved, or (`sweep=0`) nothing was swept: the method's state modifier doesn't reach the state | compute the sweep in script, level × occupancy × 0.01 by `has_active_production_method`, as `ship_construction`'s fallback does |

7. **Occupied states** (design § 5.1). Occupy, province by province, the state of our Space Program, then a battery's:
   note the month each stops (every launch, module fabrication, the reserve's Launch; the batteries' fire and sweep)
   and that each resumes when the state is retaken. "Our Launch Site Is Occupied" arrives once, and "Our Launch Site
   Is Ours Again" when it is back. Record at how many provinces `controller` turned, as for Space Command (6a/6b's
   step 20).
8. **The AI's batteries.** In an observer run: an AI builds batteries only while at war with a country that has
   fleets, up to five levels, and switches to Ground Lasers at war or once debris is Cluttered when it has Directed
   Energy Weapons. Whether the building's own AI then keeps the method it was given is a watch item.

## Lunar colonization, build 2a: six lunar worlds at stage 0 (2026-10-29)

The second build of `docs/superpowers/specs/2026-10-29-lunar-colonization-design.md` (§§ 3, 4, 8): the Moon's six worlds as stage 0 (Shackleton Crater, Peary Crater, Tranquility Base, Marius Hills, Daedalus Crater, Mare Imbrium), founded the month a fleet leaves, the Moon Landing site's discount and Shackleton's Propellant Depot. Colonization still needs the Moon Base and the Mars Landing, and the Moon Base still runs, until build 2b. The console is `event te_debug_space_race.2` and `.3` as above.

| Line in `debug.log` | When | OK means | BROKEN means | Fallback |
|---|---|---|---|---|
| `TE_SELF_CHECK OK lunar_stage0_draw world=<key> …` | once a game, the first lunar world the Races Only draw founds | the stage-0 draw found the Moon in play and founded a lunar world the month the bar filled | `TE_SELF_CHECK BROKEN lunar_stage0_draw held=… best_cost=…` (once a game): under Races Only with no target, a full bar was held three months at stage 0 with a lunar world free, so the Moon is missing from `sr_launch_best_cost` or `sr_launch_ungated_departs` read false, and Mars stays locked for everyone | read `best_cost`: above 0, `sr_window_moon_in_play` is false (check its `sr_colonization_stage >= 0` arm); at 0, give the lunar draw branches no departs test at all |
| `TE_SELF_CHECK OK/BROKEN propellant_depots_bool …` | OK once a game, once a Shackleton holder read the boolean yes and a country that lost the world (ceded, released or taken by an heir) read no; BROKEN once, on a mismatch two months running (read every month for every country, so a holder whose programme has finished counts) | Shackleton's Propellant Depot on the colonization entry reaches the country as `modifier:country_sr_propellant_depots_bool`, and leaves it with the world. Its ×0-under-blockade case comes with build 3b's lunar blockade (its section below) | `record=yes boolean=no`: the INJECT of the entry's generated declarations (`common/journal_entries/sr_sites_generated.txt`, 1.15 scaling modifiers) didn't merge, or the entry's boolean doesn't reach the country; `record=no boolean=yes`: the boolean outlived the world | use `sr_depots_by_record = yes` in place of the modifier in `sr_launch_has_depots` (`sr_launch_window_triggers.txt`) |
| `TE_SELF_CHECK BROKEN lunar_double_claim <key> …` | never, if all is well: a lunar world founded while it already had a holder | (no OK line) | two countries founded the same lunar world in one month: the dispatch's same-month founding doesn't see the first claim | test `sr_cf_targetable_<key>` again inside `sr_cf_found_now_<key>` and send the second fleet's progress back |

## Lunar colonization, build 2b: the Moon Base retired (2026-10-29)

Build 2b of `docs/superpowers/specs/2026-10-29-lunar-colonization-design.md` (§§ 4, 7): Solar System Colonization opens on the Moon Landing with Cislunar Infrastructure, and each world beyond the Moon needs the Mars Landing; a country's first lunar colony takes the Moon Base's place in the race; the Moon Base milestone is retired. Lunar blockades are build 3b's (its section below). Its old-save half (the migration, the carry, `.109` and the console's `event te_debug_space_race.8`) and the `lunar_migration` self-check went with vanilla 1.15, which loads no save from 1.14.x (#1407).

5. **A race over with the Moon free keeps everything; the Moon by choice.** In a game where every site has been claimed, with a player holding Interplanetary Trade Networks and drawing Commercial Space Industry and an AI that never colonized but runs the Interstellar Mission, free a lunar world again (a holder dead without an heir, or `event te_debug_space_race.2`'s release option on a country whose first colony is lunar). The next month: nothing is removed (the player keeps both, and its colonization reads finished). No program starts on its own: the AI's entry stays closed and its dividend stays (the entry's `possible` names the choice). Resume Solar System Colonization shows in the decisions panel; take it: the colonization bar, funding stepper, approach buttons and Target work again, the innovation cost hover bills the program, and Commercial Space Industry is gone the next month while it runs. Once the lunar world is claimed again the program stops within a month: Interplanetary Trade Networks is still there once, not twice, and Commercial Space Industry returns. An AI that takes Resume (it weighs it 100 while it takes part in the race, out of default and with a positive fixed income) loses its dividend while it runs: note how many do. Then switch a finished player to the Moon Mission: Begin Solar Colonization shows in place of Resume, and taking it runs the bar the same month (review R1). In a game whose race isn't over, the entry's `possible` hover shows no choice line: it sits in a `trigger_if` on `sr_race_over_moon_free`, and the hiding is unseen in game so far.

## Lunar colonization, build 3b: the Moon under fire at Earth (2026-10-29)

Design § 8 of `docs/superpowers/specs/2026-10-29-lunar-colonization-design.md`, Full Colonies only: Close in at Earth on a lunar world, its blockade while the holder's Earth is blockaded, no interdiction at Earth, and the AI's lunar offence. Before this build no lunar world could be blockaded: the generic blockade step needs an enemy standing off, and nobody stands off at Earth. No new self-check: everything here is script arithmetic on records the console logs (`event te_debug_space_race.6`, option a; `TE_SR_COMBAT` lines for seizures and destructions). A setup: two countries at war, one holding a lunar colony (found one with `event te_debug_space_race.2` or `.3`), the other with a fleet at Earth (option b) with assault carriers.

8. **The AI's Moon while its fleets are away.** In an observer run or at war with an AI that holds a lunar colony: when its offence or defence has sent every fleet of its own away from Earth, and an enemy fleet reaches Earth, does it lose the Moon? Its defence has no Earth arm (it never comes home for a lunar colony), and only Auto's reserve or its reserve rule puts a fleet back up. Record how often an AI loses a lunar colony this way; an Earth arm in its defence is the fix if it does.

## Colony management (2026-10-30)

Design: `docs/superpowers/specs/2026-10-30-colony-management-design.md` (the owner's play-test notes on the Colonies section). Simple and Full Colonies. The `unit_` field the Training Ground puts on the journal entry reaching the army is what vanilla's `modifiers_while_active` already do (the Caucasus war entries' `unit_offense_*`), and item 6 looks at it. Grep `debug.log` for `TE_SR_MODULES` for a colony's own builds. The follow-up (#1258) made the slot and drive technologies markers, which two self-checks read:

| Line in `debug.log` | When | OK means | BROKEN means | Fallback |
|---|---|---|---|---|
| `TE_SELF_CHECK OK/BROKEN drive_marker country=… level=…` | once a game, a month after a country running colonization first has Fusion Power | Fusion Power's `country_sr_drive_fusion_bool` (a script-only boolean) reaches the country and `sr_drive_level` reads 1 or more | the country reads no fusion drive: `modifier:` does not read a technology's script-only boolean, so every drive is lost | drop `script_only = yes` from the three drive types, as Nuclear Thermal Propulsion's boolean is declared; failing that, read `has_technology_researched` again in `sr_drive_level`, `sr_launch_has_fusion` and `sr_launch_has_antimatter`, keeping the markers for the tooltips |
| `TE_SELF_CHECK OK/BROKEN habitat_marker country=… modifier=… seen=…` | once a game, a month after a country holding a colony first has one of the five Habitat room technologies | the technology's `country_sr_habitat_room_add` reaches the country (`modifier` 0.1 or more) and its first colony's `sr_site_hab_share_now_<key>` reads it through the holder's scope (`seen`, the share less 0.5, at least it; more where the world keeps a better share from an earlier holder) | `modifier` 0: the technology's script-only share does not reach the country; `seen` below it: the scope switch (`global_var:sr_site_holder_<key> = { add = modifier:… }`) reads nothing | `modifier` 0: as `drive_marker`'s fallback, drop `script_only = yes`; `seen` short: read the holder's five technologies in `sr_site_hab_share_now_<key>` (`gen_solar_sites.render_population_values`), keeping the marker for the tooltips |

9. **The AI.** In an observer run, an AI outside the top three that holds a colony sets Emigration to Steady with a positive income, queues a module a year, and answers a self-government demand with a charter; it lets a colony go only after losing its Space Program. Cede Colony: asking an AI for its empty lunar outpost shows about −60 for the colony in the acceptance breakdown, and for a large built-up colony −200.

## Taking a module down (2026-10-31)

Owner, 2026-10-31: on a colony's page each module has a minus button that takes one level down over 12 months
(`sr_mod_dismantle_months`), one level at a time a world (`sr_colony_dismantle_sgui`; the record is the holder's
`sr_md_type_<key>` and `sr_md_left_<key>`, the work `sr_md_month_at` from `sr_mod_month`). It rests on nothing new
the engine has to prove (a variable counted down by the entry's pulse, the generated level write the landing already
uses), so no self-check. Console: `event te_debug_space_race.4`, option *Finish every module level we are taking down
now*; `TE_SR_MODULES <key>: a module level of type N dismantled` in `debug.log`.

5. **Under fire (Full Colonies).** While an enemy fleet blockades the colony, the months left stand still; when the
   colony is occupied or ceded, the line goes and the level stands. Taken back, it has the level.

## The owner's UI pass: the Base Room cell (PR 5, 2026-10-31)

The colonization overview's Base Room cell and the refresh when a base is built (UI pass design § 8;
`docs/systems/mod_systems/space_race.md` § Colony modules and Extraplanetary Base room).

4. **A batch stacks nothing.** Let several levels finish on one day (queue them in several states at once) and compare
   the country's Extraplanetary Base Room modifier before and after: one copy, at the new average, not two.

## Pausing Space Command (2026-10-31)

Pause and Resume, the AI's fiscal pause, one Space Command a nation and half fire without one
(`docs/systems/mod_systems/space_race.md` § *Fleets, Space Command and combat*: the Pause, One Space Command a nation
and No Space Command bullets). All under Full Colonies. No self-check line: each rests on a read below.

3. **Below −100%.** Run Torch or Antimatter Yards under Green Building Codes (the Global Warming entry's
   `green_building_codes_modifier`, −2.5% electricity on every building) and pause: electricity sums to −102.5%. It
   should read 0, not a negative figure, and the building shouldn't sell electricity or show a negative input.
   That is the only other source on the three goods that reaches a Space Command (`/modifier-grants`: the others sit
   on Deep-Sea Mines, the Nexus and grid stations). **Fallback** if it goes negative: the cut at −1 minus the
   building's other bonuses on the good, read as `prev.modifier:goods_input_electricity_mult` at the apply.
4. **The AI's pause (observer).** In an observer run past 2000 with AI fleet powers, find one in default or in
   deficit at peace: its Space Command carries Construction Paused (the building's modifiers), and its reserve and
   fleets stop growing. It resumes no sooner than six months later, and only once out of default with a surplus, or
   at war. An AI in deficit at war keeps building. Watch that a budget near zero doesn't flip it every month.
5. **One Space Command a nation.** Annex or form a country with a Space Command while you hold one: within a month
   the one with fewer levels is dismantled, and the feed says "Space Command Dismantled", naming its state and the
   one kept (the state names, not blanks). With the same levels, the one in your market capital stays. Two removed
   the same month bring two notices, each naming its own state (each saves its state before it posts; unverified that
   a notice keeps it). The month a building is dismantled may build that month from both (the modifier sum can lag a
   day): note it if Built a month jumps once.
   **At the source** (review of #1287, I2): move the market capital (its Space Program follows) and open the build
   menu there: Space Command is refused, its hover reading "We have no other Space Command: a nation runs one, so
   expand the one we have, or demolish it first". The old one, now outside the Space Program's state, still expands.
   Demolish it, and the new capital can build one. **The AI (observer):** an AI that annexes a Space Command with more
   levels than its own keeps the annexed one and expands it there, up to its cap; Space Command shouldn't keep
   appearing and vanishing in its capital.

## The owner's UI pass: Transfer (PR 4, 2026-10-31)

A fleet's Transfer popup, which took in Merge and Detach (UI pass design § 6; `docs/systems/mod_systems/space_race.md`
§ Popups, Transfer). Full Colonies. Self-check `xfer_step_scope` above. **Fallback** if the − and + keys don't reach the
scripted GUI: one scripted GUI per step size, as the construction market has.

6. **A damaged role keeps its ratio.** Damage a fleet (a battle), then move half its warships into a new fleet: in
   each fleet's strength hover, the warships' now over full is the old fleet's ratio, and the two fleets' warships add
   up to the old figures, now and at full. A fleet closing in or interdicting splits off a new fleet at Stand off
   (it has no target).

## The owner's UI pass: the fleet popups and posture buttons (PR 3, 2026-10-31)

Fleet Destination, Fleet Target and the posture buttons on a fleet's row (UI pass design §§ 4, 7;
`docs/systems/mod_systems/space_race.md` § Fleets, Orders), under Full Colonies. Both popups use PR 2's shell; its
items above (layer, Escape, click outside, mouse filter) apply to them too. **Fallback** if a body shows the wrong
slot: one body, read from a country variable the opening click sets (design § 3's rejected route; mind the same-click
gotcha).

## Module storage, Moon modules and the Next Module hover (2026-11-15)

From a game where eight Hellas Planitia modules held every shipment slot for a Mars window and stopped the Moon's
queue behind them. The console is `event te_debug_space_race.4` as above.

| Line in `debug.log` | When | OK means | BROKEN means | Fallback |
|---|---|---|---|---|
| `TE_SELF_CHECK OK/BROKEN module_storage country=… storage=… cap=…` | once a game, a month after a Space Program first runs a Module Storage method at half staff or more | the method's workforce-scaled `country_sr_module_storage_add` reaches its country (`storage` up to 1000 or 3000 by staffing, `cap` 500 + a year of fabrication + that) | `storage=0`: the group's country modifier doesn't reach the country (`module_fabrication`'s check covers the same route for fabrication) | read the method and the program's occupancy in script (`sr_mod_storage_runs`) and add the storage in `sr_mod_fab_storage` |

## Module goods and the AI's fabrication budget (2026-11-20)

The owner's resizing of Module Fabrication and Module Storage: no Advanced Materials on the era 10 methods, new
inputs on all of them, and each later method dearer a week but about 10% cheaper a point. No self-check: the AI's
budget reads `fixed_income` and the programme's throughput as the mission budget does.

2. **The AI's method.** In a save with AI colony holders that have queued modules, read their Space Programs
   (`scripts/analysis/save_world_report.py buildings --type building_space_program`) a year after the review: one
   with Compact Fusion Reactors and weekly fixed income well over 27M runs Fusion Shipyards; one with it and
   income under about 15M runs Orbital Assembly (or its cheapest method), not Fusion Shipyards. Funding raises the
   line with the throughput.

## The Resort Colony free of its state (#1953, 2026-11-22)

`sr_resort_state_refresh`, on each state's monthly pulse, takes the state's share of a Resort Colony's Tourism and Fine
Art output multipliers (the state's read less its owner's) back off the building as Off-World Hotels. Scope:
`docs/superpowers/specs/2026-11-22-colony-people-and-off-world-tourism-scope.md` § 2.

| Line in `debug.log` | When | OK means | BROKEN means | Fallback |
|---|---|---|---|---|
| `TE_SELF_CHECK OK/BROKEN resort_state building=… state=… country=… share=… own=…` | once a game, at the monthly refresh of the first state whose last cancel was 40% or more either way, whose owner's own Tourism line is 30% or more either way (such as Multicultural with Guaranteed Liberties, or a secret police law), and whose share has moved 5 points or less since; read before the refresh strips the cancel (a month old) | `own`, the building's Tourism read less the state's plus last month's share, is −0.05 to +0.25 (0, or a company's +0.2): the state's read carries the country's lines, the building's read carries the state's, and Off-World Hotels reaches the building at its multiplier | `own` near `share` / 100: the cancel never reached the building. Near `country`: the state's read leaves the country's lines out, so the share double-counts them. Near minus `share` / 100: the building's read leaves the state's lines out, so read the output tooltip by hand (item 1) | the first: apply the pair from `every_scope_building = { limit = { is_building_type = building_space_resort } … }` in place of `b:building_space_resort`, as `sr_eb_apply_mix` does. The second: take the share as the state's read alone. The third: if the building's output tooltip still lists the state's lines, the engine applies them though the read leaves them out, and the cancel works; if it doesn't, the state's lines never reached the resort and the cancel must go |

2. **A polluted state.** A Resort Colony in a heavily polluted state (or one in turmoil) whose Tourism Industry makes
   no Tourism. The resort's Tourism is at par: the same as an identical Resort Colony in a clean state with no
   Airport. If it is far above par, the engine clamps the state's sum at −100% before it adds the building's line:
   cap the bonus at 100 units in `sr_resort_state_good` (scope § 2, "The clamp").
## Colony people limit modules (#1954 Part B, 2026-11-22)

Slots are gone: a colony takes as many modules as its people can crew, a crew being 10,000 people (5,000 with
Artificial General Intelligence), and only Habitats have a cap, past which each costs more with no top. Five
technologies add 10 points of Habitat room each. Settlers are an amount that halves and doubles, drawn from every
state by its people, and each takes 3 Launch Capacity that the Space Program buys. An Administration costs 25
authority a staffed level. Design: `docs/superpowers/specs/2026-11-22-colony-people-limit-modules-design.md`
(§ 13 for the engine questions). The self-checks are `emigration_batch` (§ Targets, colony fleets and settlers) and
`habitat_marker` (§ Colony management), both reworded for this design; read them a week after the first month.

Console: `event te_debug_space_race.3` (g fills our colonies to half their room, e sets settlers to 2,000 a month and
sends them) and `event te_debug_space_race.4` (b fills the stock, c queues one of each module, e lands them).

10. **The AI's settlers.** In an observer run a colony-holding AI with a positive income steps its settlers up while
    fabrication's 5% leaves room, and never past its colonies' free room; in default it sets them Off.

## Marines and Defenses shared on the Moon and Mars (2026-11-24)

The owner's rule (`space_race.md`, *Shared worlds*): a holder's marines at any of its colonies on the Moon or Mars
defend each of them, its Defenses there fire for each in full and add half their hardness, the fire falls with
the attacked colony's integrity and is split over every colony of the holder's there under attack, and Land and
Embark work on the Moon. No self-check: the one comparison it adds (`sr_site_shares`, two holders through
`global_var:… ?= { global_var:… ?= this }`) is built of reads the panel already shows, and the Defenses view and
the target hover show the shared figures. Full Colonies throughout; the console is `event te_debug_space_race.6`.

7. **The AI.** An AI with a lunar colony that orders a garrison lands two battalions from a fleet at Earth within a
   month; an AI fleet coming home to Earth with no lunar garrison due keeps its marines aboard.

## Space forces personnel (2026-11-24)

Design: `docs/superpowers/specs/2026-11-24-space-forces-personnel-design.md` (the scope, PR #1990, beside it). Full
Colonies. Spacers are the mod's first pop type, so the first two rows ask whether the engine takes one at all. The
console's `event te_debug_space_race.6` option n fills the reserve (100 of each role: 50,000 personnel at 100 a
point), o puts an enemy fleet at Earth.

| Line in `debug.log` | When | OK means | BROKEN means | Fallback |
|---|---|---|---|---|
| `TE_SELF_CHECK OK/BROKEN pers_pop_type country=… spacers=… occupancy=… personnel=… want=…` | once a game, three months after a country first has a Space Forces Base of a level or more (whatever its staff; later while the base is under half staff) | the base's state holds Spacers and its `state_sr_space_personnel_add` is 0.75 to 1.5 times 1,000 × the base's levels × its occupancy (throughput moves it: −10% unincorporated, +10% a new capital, economies of scale) | `spacers=0`: the pop type, or its social class (`te_spacers_classes.txt`, one per hierarchy), doesn't load or doesn't hire (also look for a pop-type or social-class error in `error.log`); `personnel` off `want`: the method's workforce-scaled state modifier doesn't reach the state as the batteries' does | for the pop type, put Spacers in vanilla's lower class by a full restatement of `lower_class` (and the caste and Edo classes) rather than classes of their own; for the figure, compute capacity in script, level × occupancy × 1,000 by `is_building_type`, as `ship_construction`'s fallback does |
| `TE_SELF_CHECK OK/BROKEN pers_kill country=… spacers_before=… killed=… spacers_day_on=…` | once a game, a day after the first state kills a hundred or more Spacers (`space_race_events.140`) | the state's Spacers fell by at least half the count: `kill_population_in_state` with `pop_type = spacers` takes the mod's pop type | they fell by less. A weekly hire falling in that day can refill a small kill (about one game in seven), so a BROKEN with the base's staff up since wants a second game before the fallback | kill by `every_scope_pop = { limit = { is_pop_type = spacers } }` with `kill_population_percent` scaled to the count |
| `TE_SELF_CHECK OK/BROKEN pers_move_out country=… dead=… workers_before=… workers_day_on=… spacers_before=… spacers_day_on=…` (#2022) | once a game, a day after the first deaths of at least 0.3 of a state's working Spacers and at most all of them (`space_race_events.140`) | the state's working Spacers fell by at least half the dead and its Spacers by no more than twice them: `move_partial_pop` into the pop's own state leaves its people there, unemployed and still Spacers | workers barely fell (the move frees no jobs), or the Spacers fell by much more than the dead (the moved people left or changed type) | drop `sr_pers_free_jobs`: the kill alone, as before |
| `TE_SR_PERS migrate country=… in_service=… grace_until_month=…` | once a country, its first fleets month, only when an old save's fleets need more personnel than its bases give | (a record, not a check) the levels the migration built, in Space Command's state or the capital | | |
| `TE_SR_PERS migrate_modules country=… need=… grace_until_month=…` | once a save, its first month under Full Colonies after the colony modules took personnel (2026-11-25), for each country holding a Spaceport, Defenses, Black Site, Training Ground or Nuclear Command Center whose need tops its bases' capacity | (a record, not a check) the levels it built beyond those built and queued, in Space Command's state or the capital | | |

9. **The AI.** In an observer run, AI fleet powers build Space Forces Bases (the census or the Map Room's Spacers
   map shows where), and none pauses Space Command for crews while it has a base level queued.
## The colonies' costs as Launch Capacity (2026-11-25)

Module upkeep, free colony supply, colonial garrisons, a strike settlement and dome breach repairs are each a flat
Launch Capacity a week, on the Space Program building, and no longer its throughput nor a share of its base
(`docs/systems/mod_systems/space_race.md` § *The colonies' costs*). Simple or Full Colonies. No self-check line: a good's
input mult added to a building at runtime was seen working (Space Command's old upkeep), and how a building's input sums
its throughput and its mults can't be read from script, only from the tooltip (items 1 and 2).

2. **Neither funding nor the mission raises it.** Note the Launch Capacity the line adds, then fund the running
   milestone one level up: a month later the line's +% has fallen and the Launch Capacity it adds is the same. Switch
   the mission (Solar Colonization to Deep Space Exploration): the +% falls to about a fifth and the Launch Capacity is
   the same. **Fallback** if funding raised it: the engine doesn't multiply a runtime input mult by throughput, so drop
   `sr_program_throughput_factor` from `sr_emig_bill_divisor`, which Settler Launches shares (item 8 shows it too).

## A colony held by force (2026-11-25)

Under Full Colonies a colony at 100 autonomy is held by our marines there, losing battalions each month, and declares
itself free only when they fall short; on the Moon and Mars every colony of ours held there declares together
(`docs/systems/mod_systems/space_race.md` § *A colony held by force*). The engine facts it rests on each have a use in
the mod already (`law_stance` in interest group scope in `zz_te_party_join_weights.txt`, an interest group modifier at
a multiplier in `un_regime_effects.txt`, `add_radicals` with `interest_group = scope:` in
`amendment_petition_events.txt`), so there is no self-check line. The console is `event te_debug_space_race.5`, option
i (our first colony's autonomy to 100).

6. **The hold ends.** Make peace with the colony's terms back under 1: within a few months its autonomy falls under
   100, the row reads its charter or garrison again, and Colonies Held by Force leaves the interest groups a month later.

## The AI queues a Mining Complex when its base room is full (#1952, 2026-11-27)

Fix for #1952: the AI's module plan (`sr_mod_ai_plan_<key>`) queued a Mining Complex only while the country's built
Extraplanetary Base levels exceeded its room, which building never brings about: an AI government's and every
investor's base stop at the room, queued levels counted (`sr_ebase_has_room`). It now asks for one once the room is
full, queued levels counted, as the Off-World Resort's line does (#1948). Simple or Full Colonies, with Colony Modules.

1. **AI colony holders grow their room.** In an observer run past In-Situ Resource Utilization, take an AI that
   holds a colony and whose bases fill its room (as that country, `read sr_ebase_queued_levels` at or above
   `read sr_ebase_room_total`). At its next yearly review it queues a Mining Complex instead of a Research Station,
   once the colony's crews can run it. Once the complex is staffed, the room has risen by 50 a level
   (`sr_mod_mine_room`) and the AI builds bases into it. Count the AI's modules by type against an earlier run:
   more Mining Complexes and fewer Research Stations where the room was full, and no change where it was not.

## The owner's rules notes (2026-12-04)

The owner's notes of 2026-12-04 on the fleets' rules: rapid response hulls carry a few marines, resort room as
large as mine room, supply spent in flight with tenders that give more of it, and chemical rockets at 13 km/s.
No self-check: all four are script arithmetic on variables the panel shows, and the one engine form new to these
values (`floor = yes` inside an `add = { }` block) is already used in `extra_script_values.txt`. The console is
`event te_debug_space_race.6` (log our fleets and every location's forces; 100 strength of each role).

5. **The AI and supply.** An AI power at war with fleets (`te_debug_space_race.6` option a lists them):
   its new hulls come in the mix 3 warships, 1 siege, 1 carrier, 2 tenders. Over a few years of war, no AI
   fleet sits away from a dock with supply 0 (the log's supply column), and none leaves for a location whose
   leg there and back is longer than its supply less 3 months, unless it holds a Spaceport there. By chemical
   rocket no AI fleet goes to the Asteroid Belt without a Spaceport there, nor to Jupiter or beyond at all. An
   AI fleet whose Spaceport is taken while it flies there lands, spends its supply, and is then disbanded the
   month its supply is out, if it lacks the propellant for any trip out (the log line shows the slot gone, its
   crews counted lost); a player's fleet in the same place stays and loses 5% a month.

## Colony ships (2026-12-04)

Colony fleets as real fleets under Full Colonies, PR 1: Automatic dispatch
(`docs/superpowers/specs/2026-12-04-colony-ships-design.md`; `sr_colony_ship_effects.txt`). The console:
`event te_debug_space_race.3` lands every colony fleet in flight now, the programme's fleets included.

| Line in `debug.log` | When | OK means | BROKEN means | Fallback |
|---|---|---|---|---|
| `TE_SELF_CHECK OK/BROKEN colony_ship_found slot=… [site=… before=… after=… cost=…] country=…` | OK once a game, on the first founding from a fleet (the landing pass or Found; since § 14 with the colony ship strength before and after and the site's goal, and only when before − after is the goal, read on its own before the founding, apart from the figure the founding takes); BROKEN once on that founding when before − after is anything else (a reader still taking a whole ship, or the goal read after the founding moved the stage), and BROKEN once, in a slot's month that finds a programme or AI fleet carrying colony ships at a location with a world it may found and no enemy fleet there, two months after that slot was first seen so with no founding since (the mark is the slot's own, `sr_fl_<n>_cf_wait`; site 0 is an AI fleet with no site; since Stage 3 a player's fleet with no site waits for Found and is left out, and the line re-armed as `sr_cf_ship_found2_broken_logged`) | the landing pass (`sr_fl_cf_land_all`, each tick after the location records) reaches the fleet on its landing tick | the pass never reached it: the tick's order, or `sr_fl_<n>_can_found` reading something the pass doesn't | found from the slot's month instead (`sr_fl_cf_month_at`) |
| `TE_SELF_CHECK OK/BROKEN colony_ship_caught slot=… location=… [strength=… pace=… catcher_pace=…] tied=… country=…` | OK once a game, on the first fleet of colony ships alone caught after a battle tick, with the colony ship strength lost (§ 14; `ships=` before), its pace, the catcher's and whether it was tied there; BROKEN once, in a slot's month that finds a fleet of colony ships alone where a fleet of a power at war with it would catch it (at least the minimum strength, not on Avoid, at least as fast or the colony fleet tied there), a month after that slot was first seen so (the mark is the slot's own, `sr_fl_<n>_cf_prey`; an Orbital Battlestation is left out of this test, and so is a location where the owner has an armed fleet of its own, which may break the catcher every tick) | the caught pass (`sr_cf_caught_pass`, after each battle tick at the location) reaches the fleet, and the pair rule reads its pace and tie | the pass never reached it: the battle didn't run there (`sr_fl_cf_at_<loc>` unset, or `sr_battle_at`'s war test), or a player's enemy fleet was on Avoid all month | test from the slot's month instead (`sr_fl_cf_month_at`), with `sr_fl_cf_catcher_at` |
| `TE_SELF_CHECK OK/BROKEN colony_store_draw store=…->… bar=…->… cost=… goal=… country=…` | Once a game, on the first launch that draws a store at Earth (colony ships § 14, `sr_cf_spend`): the stores' total and the bar before and after, the launch's cost, and the goal the new fleet carries (0 for a Moon site, founded at once). A launch with no store logs nothing, so OK can't pass on nothing | what the stores gave and what the bar gave add up to the cost (within 0.01), and the bar paid only once no store was left (it may take back a fraction of a point) | the draw's clamp is off (the sum), or its order (the bar paid while a store was left: `sr_cf_spend`, `sr_fl_cf_draw_at`) | draw from the bar alone and let stores wait for By Hand's Go |
| `TE_SELF_CHECK OK/BROKEN colony_points_migrated slots=… strength=…` | Once a game, at the head of the first of the fleets' month or tick, a fleet power's month or the programme's month under Full after loading a save made between #2374 and § 14 (a country's pulses run on their own timers and can come first): the slots that held colony ships as a count and a stage, and the colony ship strength they carry now (count × the stage's goal). A game with no such slot logs nothing. BROKEN once, a month later, if any slot of a fleet power still holds `sr_fl_<n>_colony` or `_colony_stage` | every old fleet converted | a slot was missed (`sr_fl_cf_migrate_at`, its `cf_migrate` dispatch, or `sr_fleet_powers`) | remove the global `sr_cf_points_migrated` in the console so the migration runs again |

8. **The AI's waiting fleet.** An AI colony fleet left with nothing to found: within a month or two it flies
   home, where it is a store the next launch draws first (§ 14); one that can never come home (no propellant,
   no dock) is deleted, and so is one at Earth once no world is left unclaimed. No AI colony fleet ever goes to another world on its own.
The review of § 14 (what only the game can show):

40. **Simple pauses a store** (F1; game rules change mid-game: off pauses, on resumes). Full Colonies, a store
    of 1,000 waiting at Earth, the bar near 0: switch the rule to Simple Colonies. No launch goes ahead on the
    store's strength: the bar fills from its own progress and never reads below 0, and "Waiting at Earth" is
    gone. Switch back to Full: the store's card still reads 1,000, "Waiting at Earth" shows it again, and the
    next Automatic launch draws it first.

## Every month's progress aboard, the founding costs and the setback debt (2026-12-05)

The owner: under Full Colonies, colony ships go aboard a fleet at Earth every month rather than when the bar fills,
Colony Fleets lists what a colony takes in each place, a setback takes the bar below zero, and a colony fleet waiting
at Earth is a real fleet an enemy can catch. No self-check: the tests run the load, the slot rule, the draw and the
debt from the files.

7. **Events.** The Solar System Colonization flavor events that need some progress still fire under Full, where the
   bar stays near zero.

## Leg Out, the By Hand windows, confederations and colony sets (#2419, #2390, #2061, 2026-12-17)

No self-checks: each reads variables the mod already reads elsewhere. What only the game shows:

1. **Leg Out (#2419).** Under Full Colonies, build a fleet of rapid response alone on chemical rockets. Its page in the
   Fleets window shows "Leg Out: Fast" under Pursue; a fleet with any other role shows no such button. The destination
   popup's Ceres or Vesta row shows the fast leg (about 7 months to Ceres). Click it to "Leg Out: Ordinary": the same
   row now shows the slower leg and its smaller propellant at once, and Go flies that leg. Back at Fast, the fast leg
   returns. A fleet in flight keeps its leg after a click.
3. **A confederation (#2061).** `te_debug_space_race.2` or the console: free two colonies on the Moon (let them go at
   their self-government demand). Within a month every player in the race gets "The <name>" (one of three names), the
   Autonomy view shows the confederation's line above the free rows with its hover, and each member's Free in the Solar
   System list adds "It belongs to the <name>…" on hover. Supply one member: the ties with the other rise 1 a month.
   Take one back (its petition): the line and the hover's sentence go.
4. **Colony sets.** Hold all six lunar sites (Cede Colony from an AI, or found them): within a month "One Flag on the
   Moon" fires once, its picture draws, and the site names read as names, not keys. Each option's modifier shows ten
   years. Cede one away and take it back: no second event.

## The colony economy (2026-12-24)

Switched off for the next release (2026-12-25), so set it to `always = yes` on a scratch copy to test (`te_solar_expansion_on`). Only what neither
the panel nor the log would show failing:

1. **Exports reach the budget.** Hold a peopled colony with a Space Program. After a month the Budget panel's income shows
   Colony Exports, the same sum as "Colony exports a week" in the Colonies section's People view.
2. **The imports are billed.** The Space Program's Launch Capacity use rises by "Colonies' Launch Capacity a week".
3. **A blockaded colony goes hungry.** Under Full Colonies, blockade a new colony at low Self-Sufficiency: exports and
   imports read 0 and "Cut off", and its people fall month by month. Lift it: both come back within a month.
4. **Terraforming survives the new sites.** Load a save with Mercury, Venus or Titan part or fully terraformed, from
   before the switch went on. After a month the world reads the same percentage as before, and a finished one is still finished.
5. **No first-month bill.** In the same save, the Space Program's Launch Capacity use in the first month is no higher than in
   the second: no colony is billed before its industry is set.
